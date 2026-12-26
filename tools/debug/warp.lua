-- Debug warp: from a cold boot, land on any screen or story event. Docs: docs/debug.md.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='mainmenu'" --frames 900 --sheet
--   SCENE: a name in SCENES below, or 'ev<N>' for the story event whose script is evt_eventlist entry N (even).
--   TEXT={'..'}         string viewer: every string the screen draws is replaced by these bytes (Lua string);
--                       with once=true only the first (the congratulations screen scatters the rest)
--   CHOICE={'..','..'}  choice viewer: the next choice shows these 2 or 3 strings (Shift-JIS bytes)
--             Both need emu.py --debugger (exec hooks). tools/debug/view.py builds them from a string id.
--   scene_states.py also passes SCENE_FLAG/SCENE_VAL; this logs SCENE_OK/SCENE_FAIL when the check flips.
-- Warping uses RAM writes only (exec hooks can miss under the JIT).

local TABLE, STRIDE = 0x20401b4, 0x4c -- module table: char name[0x40]; init, main, exit
local NEXT = 0x204c4c8                -- the module to start next; it stays set while that module runs
local SAVE = 0x2046bb4                -- save data in RAM (magic word first)
local PHOTO = 0x204c540               -- pointer to the ghost photo module's state (+8: current step function)
-- START_UP's code never runs again after boot, so it holds the stubs and the proof bytes
local STUB = 0x2007c64
local LOADED = STUB + 36              -- the event script index the event module started (written by the stub)
local MARK = 0x2007d00                -- 1 once the scene's condition held: the SCENE_FLAG of every scene
local CALL = STUB + 0x40              -- the fake module for scene.call
local SHOW_CHOICE = 0x2027d7c         -- r0: count; r1, r2, r3, [sp]: the strings
local EVENT_LOAD_BL, EVENT_START_BL = 0x2024410, 0x2024418
local LOAD_FN, START_FN = 0x2022960, 0x2022adc
local PHOTO_PICK = 0x2009e20          -- bl (next photo index) -> mov r0, #N
local PHOTO_BRANCH = 0x2009ea8        -- bl (photo title step) -> bl another step
local SET_TEXT = 0x200503c            -- r1: the string a text box is about to draw
local SELECT = 0x204c900              -- non-zero while an event script's choice buttons are up
local TEXT_BUF = 0x200a600            -- viewerEx.c's code (nothing creates that task): 1 KB for the viewer
local MODULE = { title = 1, mainmenu = 2, option = 3, credits = 4, photo = 5, tutorial = 6, bloodfade = 7,
  saveinit = 8, event = 9, story_intro = 10 }

-- ENTER: a step function the branch patch calls. WAIT: the step it stores while its screen is up (the proof).
local ENTER = { explanation = 0x200a15c, confirm = 0x200a268, answer = 0x200a2f8, photoend = 0x200a3a8,
  result = 0x200a36c }
local WAIT = { title = 0x2009f70, story = 0x2009fe0, daub = 0x200a0ac, explanation = 0x200a194,
  confirm = 0x200a2b0, answer = 0x200a334, photoend = 0x200a3e4, result = 0x200a36c, place = 0x2009f00,
  congrats = 0x200a428 }

-- input = { {frame, x, y}, .. } taps on the lower screen, frames counted from the module start;
-- mash = {x, y, period} taps for ever. save = {[offset in save data] = byte}. step = photo step that proves it.
local SEEN_TUTORIAL = { [9] = 1 }
local function photo(t)
  t.mod, t.save, t.photo = MODULE.photo, t.save or SEEN_TUTORIAL, t.photo or 0
  return t
end
local TO_PHOTO = { { 250, 225, 172 }, { 360, 225, 172 }, { 470, 225, 172 }, { 680, 225, 172 }, { 800, 225, 172 } }
-- every photo solved (bit 0x76+n of the save flags at +8) and the tutorial seen: the congratulations screen
local ALL_SOLVED = {}
for n = 0, 99 do
  local bit = 0x76 + n
  local at = 8 + math.floor(bit / 8)
  ALL_SOLVED[at] = (ALL_SOLVED[at] or 0) + 2 ^ (bit % 8)
end
ALL_SOLVED[9] = (ALL_SOLVED[9] or 0) + 1
local function after(list, more)
  local out = {}
  for _, s in ipairs(list) do out[#out + 1] = s end
  for _, s in ipairs(more) do out[#out + 1] = s end
  return out
end

local SCENES = {
  title = { mod = MODULE.title },
  mainmenu = { mod = MODULE.mainmenu },
  option = { mod = MODULE.option },
  credits = { mod = MODULE.credits },
  saveinit = { mod = MODULE.saveinit },
  tutorial = { mod = MODULE.tutorial },
  story_intro = { mod = MODULE.story_intro },
  photo_tutorial = { mod = MODULE.photo },
  photo_title = photo({ step = WAIT.title }),
  photo_story = photo({ step = WAIT.story, input = { { 250, 225, 172 }, { 360, 225, 172 } } }),
  photo_daub = photo({ step = WAIT.daub, input = TO_PHOTO }),
  -- command button, give up, then (photo_next) yes on the confirm dialog
  photo_giveup = photo({ step = WAIT.daub, input = after(TO_PHOTO, { { 1000, 240, 175 }, { 1080, 237, 81 } }) }),
  photo_next = photo({ step = WAIT.result,
    input = after(TO_PHOTO, { { 1000, 240, 175 }, { 1080, 237, 81 }, { 1250, 80, 100 } }) }),
  photo_timeup = photo({ step = WAIT.result, input = TO_PHOTO }),
  photo_solved = photo({ step = WAIT.explanation, branch = ENTER.explanation }),
  photo_askanswer = photo({ step = WAIT.confirm, branch = ENTER.confirm }),
  photo_answer = photo({ step = WAIT.answer, branch = ENTER.answer }),
  photo_end = photo({ step = WAIT.photoend, branch = ENTER.photoend }),
  photo_congrats = photo({ step = WAIT.congrats, branch = ENTER.result, save = ALL_SOLVED }),
}
-- the title menu once every photo is solved (its photo item greys out)
SCENES.mainmenu_done = { mod = MODULE.mainmenu, save = ALL_SOLVED }
-- save data erase: "yes" on the confirm, twice
SCENES.saveinit_again = { mod = MODULE.saveinit, input = { { 200, 95, 122 } } }
SCENES.saveinit_run = { mod = MODULE.saveinit, input = { { 200, 95, 122 }, { 420, 95, 122 } } }
-- the story: ev8 is the player's room. Tap the message away, then the command button opens the floor plan;
-- its "end" button (top right) asks to confirm. flag: a global that is non-zero while that screen is up
-- (one tap shows a long message whole, the next clears it)
local TO_PLAN = { { 200, 128, 30 }, { 260, 128, 30 }, { 320, 128, 30 }, { 460, 240, 176 } }
SCENES.floorplan = { mod = MODULE.event, event = 8, input = TO_PLAN, flag = 0x204c924 }
SCENES.quit_confirm = { mod = MODULE.event, event = 8, input = after(TO_PLAN, { { 660, 232, 16 } }),
  flag = 0x204c61c }
-- the save error windows, which only a failing cartridge shows: call their openers
SCENES.error_save = { call = { 0x2004244, 0 }, flag = 0x204c4d8 }
SCENES.error_load = { call = { 0x2004244, 1 }, flag = 0x204c4d8 }
SCENES.error_broken = { call = { 0x2003dc0, 0 }, flag = 0x204c4d4 }
-- the whisper (mainlist 46) a solved photo shows: successDirect.c's opener
SCENES.photo_whisper = { call = { 0x20131bc, 0 }, flag = 0x204c580 }
-- the cards after a wrong mark (missWindow.c), which the game picks at random per kind: patch the pick. miss_toomuch
-- is in the archive, but no kind picks it
for name, first in pairs({ wrong = 0x1a, notthere = 0x1d, notenough = 0x20, more = 0x23, toomuch = 0x26, over = 0x29 }) do
  SCENES["miss_" .. name] = { call = { 0x201bc1c, 0, 0x80 }, flag = 0x204c638, patch = { 0x201ba3c, 0xe3a04000 + first } }
end
-- the "time's up" screen alone (timeUp.c)
SCENES.time_up = { call = { 0x201fc28, 0 }, flag = 0x204c64c }
-- the photo list (plistCtrl.c), five titles a page: the album in the story (photos 0-99), and the menu's locked
-- "What's this?" item (the bonus photos 100-107), with every photo solved
local BONUS = {}
for bit = 0x76 + 100, 0x76 + 107 do
  local at = 8 + math.floor(bit / 8)
  BONUS[at] = (BONUS[at] or 0) + 2 ^ (bit % 8)
end
SCENES.photolist = { call = { 0x2021d6c, 0 }, flag = 0x204c66c, save = ALL_SOLVED }
-- the same with photos 2-9 and on unsolved: their titles are masked
SCENES.photolist_locked = { call = { 0x2021d6c, 0 }, flag = 0x204c66c, save = { [9] = 1, [22] = 0xc0 } }
SCENES.bonuslist = { call = { 0x2021d6c, 1 }, flag = 0x204c66c, save = BONUS }
-- picking a title opens the photo's viewer (viewerEx.c)
SCENES.photoviewer = { call = { 0x200a52c, 0 }, flag = 0x204c544, save = ALL_SOLVED }
-- the ten famous-place map screens: shown before photo number 10, 20, .. 100
for k = 0, 9 do
  SCENES["place" .. k] = photo({ photo = 9 + 10 * k, step = WAIT.place })
end

local event, scene
if SCENE and SCENE ~= "" then
  local n = tostring(SCENE):match("^ev(%d+)$")
  if n then
    event = tonumber(n)
    if event % 2 ~= 0 then error("warp.lua: event scripts have even indexes, got " .. n) end
    scene = { mod = MODULE.event }
  elseif tostring(SCENE):match("^choice(%d+)$") then
    -- tap through the script (above where the buttons appear) until its choice is up
    event = tonumber(tostring(SCENE):match("^choice(%d+)$"))
    scene = { mod = MODULE.event, mash = { 128, 30, 40 }, choice = true }
  else
    local p = tostring(SCENE):match("^photo(%d+)$") -- photo<N>: that photo's title, story and daub screen
    scene = p and photo({ photo = tonumber(p), step = WAIT.title }) or SCENES[SCENE]
    -- solved<N>: photo N's explanation; whisper<N>: the N-th whisper (mainlist 46)
    local s, w = tostring(SCENE):match("^solved(%d+)$"), tostring(SCENE):match("^whisper(%d+)$")
    if s then -- save bit 1: no map screens (they come first for every tenth photo)
      scene = photo({ photo = tonumber(s), step = WAIT.explanation, branch = ENTER.explanation, save = { [8] = 2, [9] = 1 } })
    end
    if w then scene = { call = { 0x20131bc, tonumber(w) }, flag = 0x204c580 } end
    if not scene then error("warp.lua: no scene " .. tostring(SCENE)) end
  end
end
if scene and scene.event then event = scene.event end
if scene and scene.call then scene.mod = MODULE.bloodfade end -- the entry the fake module takes over

local word = memory.writedword

local function branch(op, from, to)
  return op + math.floor((to - (from + 8)) / 4) % 0x1000000
end

local function patch_event(n)
  -- stub 1: r1 = n (script entry), r3 = its text block, tail-call the loader
  word(STUB, 0xe59f1004)      -- ldr r1, [pc, #4]
  word(STUB + 4, 0xe59f3004)  -- ldr r3, [pc, #4]
  word(STUB + 8, branch(0xea000000, STUB + 8, LOAD_FN))
  word(STUB + 12, n)
  word(STUB + 16, n + 1)
  -- stub 2: r0 = n, record it, tail-call the starter
  word(STUB + 20, 0xe59f0004) -- ldr r0, [pc, #4]
  word(STUB + 24, 0xe58f0004) -- str r0, [pc, #4]
  word(STUB + 28, branch(0xea000000, STUB + 28, START_FN))
  word(STUB + 32, n)
  word(LOADED, 0xffffffff)
  word(EVENT_LOAD_BL, branch(0xeb000000, EVENT_LOAD_BL, STUB))
  word(EVENT_START_BL, branch(0xeb000000, EVENT_START_BL, STUB + 20))
end

local function patch_scene()
  if event then patch_event(event) end
  if scene.photo then word(PHOTO_PICK, 0xe3a00000 + scene.photo) end
  if scene.branch then word(PHOTO_BRANCH, branch(0xeb000000, PHOTO_BRANCH, scene.branch)) end
  for offset, value in pairs(scene.save or {}) do memory.writebyte(SAVE + offset, value) end
  if scene.patch then word(scene.patch[1], scene.patch[2]) end
  if scene.call then
    local fn, arg = scene.call[1], scene.call[2]
    word(CALL, 0xe92d4008)        -- init: push {r3, lr}
    word(CALL + 4, 0xe3a00000 + arg) -- mov r0, #arg
    word(CALL + 8, 0xe3a01000 + (scene.call[3] or 0)) -- mov r1, #arg
    word(CALL + 12, branch(0xeb000000, CALL + 12, fn))
    word(CALL + 16, 0xe8bd8008)   -- pop {r3, pc}
    word(CALL + 20, 0xe3a00000)   -- main: mov r0, #0 (keep running)
    word(CALL + 24, 0xe12fff1e)   -- bx lr (also the exit)
    local entry = TABLE + STRIDE * scene.mod + 0x40
    word(entry, CALL)
    word(entry + 4, CALL + 20)
    word(entry + 8, CALL + 24)
  end
end

local function reached()
  if scene.flag then return memory.readdword(scene.flag) ~= 0 end
  if event then
    return memory.readdword(LOADED) == event and (not scene.choice or memory.readdword(SELECT) ~= 0)
  end
  if scene.step then
    local p = memory.readdword(PHOTO)
    return p >= 0x2000000 and p < 0x2400000 and memory.readdword(p + 8) == scene.step
  end
  return memory.readdword(NEXT) == scene.mod
end

-- emu.py sets the pad and stylus before every frame, so taps are set from L.on_before (which runs after it)
local function touch(at, x, y)
  if at >= 0 and at < 6 then stylus.set({ x = x, y = y, touch = true }) end
end

-- write s and a NUL at address a; returns the address after it
local function put(a, s)
  for k = 1, #s do memory.writebyte(a + k - 1, s:byte(k)) end
  memory.writebyte(a + #s, 0)
  return a + #s + 1
end

if TEXT then
  if #TEXT[1] >= 1024 then error("warp.lua: TEXT is longer than the 1 KB buffer") end
  local shown = false
  L.on_exec(SET_TEXT, function()
    if shown and TEXT.once then return end
    shown = true
    put(TEXT_BUF, TEXT[1])
    memory.setregister("arm9.r1", TEXT_BUF)
    L.log("TEXT " .. #TEXT[1])
  end)
end

if CHOICE then
  L.on_exec(SHOW_CHOICE, function()
    local at = TEXT_BUF + 1024
    for i, s in ipairs(CHOICE) do
      memory.setregister("arm9.r" .. i, at)
      at = put(at, s)
    end
    memory.setregister("arm9.r0", #CHOICE)
    L.log("CHOICE " .. #CHOICE)
  end)
end

-- with no scene (scene_states.py --sav-cases) only the flag check runs
local original, redirected, started, done, last, now = {}, nil, nil, not scene, nil, 0
L.on_before(function()
  if not started then return end
  local at = now - started
  for _, step in ipairs(scene.input or {}) do touch(at - step[1], step[2], step[3]) end
  if scene.mash and not done then touch(at % scene.mash[3], scene.mash[1], scene.mash[2]) end
end)
L.on_frame(function(n)
  now = n
  if scene then
    if not redirected then
      -- point the TITLE entry (the module START_UP goes to) at the wanted module's functions
      for k = 0, 2 do
        original[k] = memory.readdword(TABLE + STRIDE + 0x40 + 4 * k)
        word(TABLE + STRIDE + 0x40 + 4 * k, memory.readdword(TABLE + STRIDE * scene.mod + 0x40 + 4 * k))
      end
      redirected = true
    elseif not started and memory.readdword(NEXT) == 1 then
      started = n
      patch_scene()
      memory.writebyte(MARK, 0)
      L.log("WARP " .. SCENE .. " frame " .. n)
    elseif started and n == started + 4 then
      for k = 0, 2 do word(TABLE + STRIDE + 0x40 + 4 * k, original[k]) end
      word(NEXT, scene.mod)
    end
    if started then
      local at = n - started
      if not done and at > 4 and reached() then
        done = true
        memory.writebyte(MARK, 1)
        L.log("REACHED " .. SCENE .. " frame " .. n)
      end
    end
  end
  if SCENE_FLAG then
    local ok = done and memory.readbyte(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
