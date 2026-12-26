-- Hold the story at step STEP (1-101): 0x2024d3c, which works out the current step (0-based) from the save flags,
-- returns STEP-1. For playtest sessions that start in a later chapter:
--   play.py SESSION --rom ROM --script tools/lua/story.lua --var STEP=51 --wait 900
L.on_frame(function()
  memory.writedword(0x2024d3c, 0xe3a00000 + STEP - 1) -- mov r0, #STEP-1
  memory.writedword(0x2024d40, 0xe12fff1e)            -- bx lr
end)
