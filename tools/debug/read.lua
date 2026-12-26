-- Plays a scene through as a reader would, after warp.lua: logs every string the game sets, shoots every full page,
-- then taps on. RAM polling only, so it runs at full speed under the JIT. Driven by tools/cover.py.
--   READ = {
--     tap = {x, y},         where a tap turns the page (lower screen)
--     idle = 600,           stop after this many frames with no new text and nothing left to tap (1500 before the first)
--     poke = 60,            also tap every N idle frames (photo screens: story, then the picture)
--     choose = 1,           which button to press when the script offers a choice
--     upto = 0x200a0ac,     stop once the photo module reaches this step
--     view = {'..', ..},    string viewer: once the first message waits, show these strings in its box instead
--   }
-- Log lines: "STR <context> <frame> <hex bytes>", "PAGE <shot> <n>", "MISSED <n>" (a page went before its shot).

local CONTEXTS = { top = 0x204a5f0, box = 0x204c690, upper = 0x204c720 }
local ONE_ARG = { [1] = true, [7] = true, [9] = true, [0xb] = true, [0xd] = true }
local CLEARS = { [5] = true, [0xa] = true, [0x11] = true }
local PHOTO_STATE, CHOICE_UP = 0x204c540, 0x204c900
local VIEW_BUF = 0x2011000 -- the photo mode's explanation.c: 4 KB of code that never runs in a story event
local SETTLE = 5           -- frames from a full page to its shot (glyphs are drawn a frame late; frames were skipped)
local rb, rd, wd = memory.readbyte, memory.readdword, memory.writedword

local shots, last, shown = 0, 0, {}
local tapping, tap_at = nil, 0
local viewing, viewed = false, 0

-- the string at p: its bytes to the end marker, and the pages in it: {last = address of the code that ends it, ink}
local function scan(p)
  local bytes, pages, ink, at = {}, {}, false, p
  while #bytes < 4096 do
    local c = rb(at)
    local n, code = 1, nil
    if c == 0x0f then
      code = rb(at + 1)
      n = ONE_ARG[code] and 3 or 2
    elseif c >= 0x81 and c <= 0x9f or c >= 0xe0 and c <= 0xef then n, ink = 2, true
    elseif c > 0x20 then ink = true end
    for k = 0, n - 1 do bytes[#bytes + 1] = string.format("%02x", rb(at + k)) end
    if code == 0 or CLEARS[code] then
      pages[#pages + 1] = { last = at, ink = ink }
      ink = false
    end
    at = at + n
    if code == 0 then break end
  end
  return table.concat(bytes), pages, at
end

local function tap(x, y, n)
  if not tapping then tapping, tap_at = { x = x, y = y, touch = true }, n end
end

L.on_before(function()
  if not tapping then return end
  local at = L.frame - tap_at
  if at < 6 then stylus.set(tapping) elseif at > 16 then tapping = nil end
end)

-- end the run a few drawn frames from now, so the final shot is not an undrawn one
local stopping
local function stop(why, n)
  if stopping then return end
  stopping = n
  L.log(why .. " " .. n)
  L.skip_render(false)
end

local function show_next(ctx, n)
  viewed = viewed + 1
  local s = READ.view[viewed]
  if not s then stop("VIEWED", n) return end
  -- clear first; the engine skips the two bytes after a clear unless the next one is 0
  s = "\15\10\15\4" .. s .. "\0\15\6\15\0"
  if #s > 4096 then error("read.lua: string too long for the viewer") end
  for k = 1, #s do memory.writebyte(VIEW_BUF + k - 1, s:byte(k)) end
  for _, offset in ipairs({ 0x24, 0x30, 0x38, 0x40, 0x44, 0x48, 0x4c, 0x50 }) do wd(ctx + offset, 0) end
  wd(ctx + 0x2c, rd(ctx + 0x28))
  wd(ctx + 8, VIEW_BUF)
  L.log("VIEW " .. viewed .. " " .. n)
end

L.skip_render(true)
L.on_frame(function(n)
  if stopping then
    if n >= stopping + 5 then L.stop() end
    return
  end
  local waiting, busy = false, false
  for name, ctx in pairs(CONTEXTS) do
    local p, now = rd(ctx + 8), shown[name]
    if p ~= 0 and (p < 0x2000000 or p >= 0x2400000) then p = 0 end
    if p ~= 0 and (not now or now.gone or p < now.p or p >= now.stop) then
      local hex, pages, stop = scan(p)
      now = { p = p, stop = stop, pages = pages, page = 1, start = n }
      shown[name] = now
      last = n
      L.log(string.format("STR %s %d %s", name, n, hex))
    end
    if now and not now.gone then
      if p ~= now.at then now.at, last = p, n end
      -- pages the pointer has passed
      while now.pages[now.page] and p ~= 0 and p > now.pages[now.page].last do
        local page = now.pages[now.page]
        if page.ink and not page.shot then L.log("MISSED " .. n) end
        now.page, last = now.page + 1, n
      end
      local page = now.pages[now.page]
      -- full: at the code that ends the page, or waiting for a touch just before it, or the string is over
      local full = page and (p == 0 or p == page.last or rd(ctx + 0x40) ~= 0)
      if page and p ~= 0 then busy = true end
      -- a page wiped without a wait stays up for a moment only: be ready for its last characters
      local brief = page and page.ink and not page.shot and p ~= 0 and rb(page.last + 1) == 0xa
      if brief and p >= page.last - 24 then L.skip_render(false) end
      if brief and p >= page.last - 2 then full = true end
      if full and not page.full then
        page.full = n
        if page.ink then L.skip_render(false) end
        -- a text drawn at once (photo titles) comes with its screen still fading in
        page.settle = brief and 1 or name == "top" and n < now.start + 5 and 50 or SETTLE
      end
      if full and page.ink and not page.shot and n >= page.full + page.settle then
        shots = shots + 1
        page.shot = string.format("p%04d", shots)
        L.shot(page.shot)
        L.skip_render(true)
        L.log("PAGE " .. page.shot .. " " .. n)
        last = n
      end
      if full and (page.shot or not page.ink) and p ~= 0 and rd(ctx + 0x40) ~= 0 then waiting = ctx end
      if p == 0 and (not page or page.shot or not page.ink) then now.gone = true end
    end
  end
  if READ.view then
    -- once the scene's own message is over (its window stays up until a tap), then at the [wait] after each string
    for name, now in pairs(shown) do
      local ctx = CONTEXTS[name]
      local final = now.pages[#now.pages]
      if name ~= "top" and (now.gone and not viewing or
          viewing == ctx and rd(ctx + 8) == now.stop - 4 and (final.shot or not final.ink)) then
        viewing = ctx
        show_next(ctx, n)
        shown[name] = nil
        return
      end
    end
  end
  if waiting then tap(READ.tap[1], READ.tap[2], n) end
  if rd(CHOICE_UP) ~= 0 and n > last + 40 then
    if not READ.choice_shot then
      READ.choice_shot = true
      L.skip_render(false)
    elseif not READ.choice_done then
      READ.choice_done = true
      L.shot("choice")
      L.log("CHOICE " .. n)
      L.skip_render(true)
    else
      tap(128, READ.choose or 50, n)
      READ.choice_shot, READ.choice_done = nil, nil
    end
    last = n
  elseif READ.poke and not busy and n > last + READ.poke and (n - last) % READ.poke == 0 then
    tap(READ.tap[1], READ.tap[2], n)
  end
  if READ.upto then
    local p = rd(PHOTO_STATE)
    if p >= 0x2000000 and p < 0x2400000 and rd(p + 8) == READ.upto then stop("DONE", n) end
  end
  -- some events open on a long black screen
  if n > last + (next(shown) and READ.idle or 1500) and n > 600 then stop("IDLE", n) end
end)
