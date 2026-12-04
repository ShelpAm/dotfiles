-- This is an example Hyprland Lua config file.
-- Refer to the wiki for more information.
-- https://wiki.hypr.land/Configuring/Start/

-- Please note not all available settings / options are set here.
-- For a full list, see the wiki

-- You can (and should!!) split this configuration into multiple files
-- Create your files separately and then require them like this:
-- require("myColors")


MainMod = "SUPER" -- Window key

------------------
---- MONITORS ----
------------------

EndpointBuiltin = "desc:BOE 0x0B8B 0x00000001"
EndpointMain = "desc:ViewSonic Corporation VX24G26J-4K YPU262200527"
EndpointSide = "desc:Xiaomi Corporation Redmi 27 NU 3948623S9134E"

-- See https://wiki.hypr.land/Configuring/Basics/Monitors/
hl.monitor({
    output = EndpointBuiltin,
    mode = "2560x1600@240",
    position = "2050x0",
    -- scale = 1.78125,
    scale = 1.6,
    -- scale = "auto",
})
hl.monitor({
    output = EndpointMain,
    -- mode = "1920x1080@160",
    mode = "3840x2160@160",
    position = "0x0",
    scale = 1.888,
    -- vrr = 2,
})
-- No longer used.
-- hl.monitor({
--     output = EndpointSide,
--     mode = "3840x2160@60",
--     position = "auto",
--     scale = 1.5,
-- })


---------------------
---- MY PROGRAMS ----
---------------------

-- Set programs that you use
-- Here use global variables to let submodules know them
Terminal    = "ghostty"
FileManager = "dolphin"
Menu        = "hyprlauncher"
-- local terminal    = "ghostty"
-- local fileManager = "nautilus"
-- local menu        = "hyprlauncher"


require('user.autostart')
require('user.env')
require('user.permissions')


-----------------------
---- LOOK AND FEEL ----
-----------------------

-- Refer to https://wiki.hypr.land/Configuring/Basics/Variables/
hl.config({
    general = {
        gaps_in          = 5,
        gaps_out         = 10,

        border_size      = 1,

        col              = {
            active_border   = "rgba(2563ebdd)",
            inactive_border = "rgba(94a3b8aa)",
        },

        -- Set to true to enable resizing windows by clicking and dragging on borders and gaps
        resize_on_border = false,

        -- Please see https://wiki.hypr.land/Configuring/Advanced-and-Cool/Tearing/ before you turn this on
        allow_tearing    = false,

        -- layout           = "dwindle",
        layout           = "scrolling",
    },

    decoration = {
        rounding         = 10,
        rounding_power   = 2,

        -- Change transparency of focused and unfocused windows
        active_opacity   = 1.0,
        inactive_opacity = 1.0,

        shadow           = {
            enabled      = true,
            range        = 10,
            render_power = 3,
            color        = 0x33111827,
        },

        blur             = {
            enabled  = true,
            size     = 1,
            passes   = 4,
            vibrancy = 0.1696,
        },

        -- screen_shader    = "~/.config/hypr/shaders/summer.glsl",
    },

    animations = {
        enabled = true,
    },

    xwayland = {
        force_zero_scaling = true, -- Prevent wechat from being blurry, when scaling factor is float.
    },

    opengl = {
        nvidia_anti_flicker = true,
    }
})

-- Default curves and animations, see https://wiki.hypr.land/Configuring/Advanced-and-Cool/Animations/
hl.curve("easeOutQuint", { type = "bezier", points = { { 0.23, 1 }, { 0.32, 1 } } })
hl.curve("easeInOutCubic", { type = "bezier", points = { { 0.65, 0.05 }, { 0.36, 1 } } })
hl.curve("linear", { type = "bezier", points = { { 0, 0 }, { 1, 1 } } })
hl.curve("almostLinear", { type = "bezier", points = { { 0.5, 0.5 }, { 0.75, 1 } } })
hl.curve("quick", { type = "bezier", points = { { 0.15, 0 }, { 0.1, 1 } } })

-- Default springs
-- hl.curve("easy", { type = "spring", mass = 1, stiffness = 71.2633, dampening = 15.8273644 })
hl.curve("easy", { type = "spring", mass = 1, stiffness = 250, dampening = 30 })

hl.animation({ leaf = "global", enabled = true, speed = 10, bezier = "default" })
hl.animation({ leaf = "border", enabled = true, speed = 5.39, bezier = "easeOutQuint" })
hl.animation({ leaf = "windows", enabled = true, speed = 4.79, spring = "easy" })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 4.1, spring = "easy", style = "popin 87%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 1.49, bezier = "linear", style = "popin 87%" })
hl.animation({ leaf = "fadeIn", enabled = true, speed = 1.73, bezier = "almostLinear" })
hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.46, bezier = "almostLinear" })
hl.animation({ leaf = "fade", enabled = true, speed = 3.03, bezier = "quick" })
hl.animation({ leaf = "layers", enabled = true, speed = 3.81, bezier = "easeOutQuint" })
hl.animation({ leaf = "layersIn", enabled = true, speed = 4, bezier = "easeOutQuint", style = "fade" })
hl.animation({ leaf = "layersOut", enabled = true, speed = 1.5, bezier = "linear", style = "fade" })
hl.animation({ leaf = "fadeLayersIn", enabled = true, speed = 1.79, bezier = "almostLinear" })
hl.animation({ leaf = "fadeLayersOut", enabled = true, speed = 1.39, bezier = "almostLinear" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 1.94, bezier = "almostLinear", style = "fade" })
hl.animation({ leaf = "workspacesIn", enabled = true, speed = 1.21, bezier = "almostLinear", style = "fade" })
hl.animation({ leaf = "workspacesOut", enabled = true, speed = 1.94, bezier = "almostLinear", style = "fade" })
hl.animation({ leaf = "zoomFactor", enabled = true, speed = 7, bezier = "quick" })

-- Ref https://wiki.hypr.land/Configuring/Basics/Workspace-Rules/
-- "Smart gaps" / "No gaps when only"
-- uncomment all if you wish to use that.
-- hl.workspace_rule({ workspace = "w[tv1]", gaps_out = 0, gaps_in = 0 })
-- hl.workspace_rule({ workspace = "f[1]", gaps_out = 0, gaps_in = 0 })
-- hl.window_rule({
--     name        = "no-gaps-wtv1",
--     match       = { float = false, workspace = "w[tv1]" },
--     border_size = 0,
--     rounding    = 0,
-- })
-- hl.window_rule({
--     name        = "no-gaps-f1",
--     match       = { float = false, workspace = "f[1]" },
--     border_size = 0,
--     rounding    = 0,
-- })

-- See https://wiki.hypr.land/Configuring/Layouts/Dwindle-Layout/ for more
hl.config({
    dwindle = {
        preserve_split = true, -- You probably want this
    },
})

-- See https://wiki.hypr.land/Configuring/Layouts/Master-Layout/ for more
hl.config({
    master = {
        new_status = "master",
    },
})

-- See https://wiki.hypr.land/Configuring/Layouts/Scrolling-Layout/ for more
hl.config({
    scrolling = {
        fullscreen_on_one_column = true,
        follow_min_visible = 0.5,
    },
})

----------------
----  MISC  ----
----------------

hl.config({
    misc = {
        force_default_wallpaper = -1,    -- Set to 0 or 1 to disable the anime mascot wallpapers
        disable_hyprland_logo   = false, -- If true disables the random hyprland logo / anime girl background. :(

        -- Allow keyboard/mouse to wake display from dpms off
        mouse_move_enables_dpms = true,
        key_press_enables_dpms  = true,

    },
})


---------------
---- INPUT ----
---------------

hl.config({
    input = {
        kb_layout    = "us",
        kb_variant   = "",
        kb_model     = "",
        kb_options   = "",
        kb_rules     = "",

        follow_mouse = 1,

        repeat_delay = 250,

        sensitivity  = 0, -- -1.0 - 1.0, 0 means no modification.

        touchpad     = {
            natural_scroll = false,
        },
    },
})

hl.gesture({
    fingers = 3,
    direction = "horizontal",
    action = "workspace"
})

-- Example per-device config
-- See https://wiki.hypr.land/Configuring/Advanced-and-Cool/Devices/ for more
hl.device({
    name        = "razer-razer-viper-ultimate",
    sensitivity = -0.5,
})

hl.device({
    name        = "razer-razer-viper-ultimate-1",
    sensitivity = -0.5,
})


require('user.keybindings')
require('user.screenshot')
require('user.screenrecord')
require('user.screenpick')
require('user.workspaces')

-- Frosted top bar and its transparent popup input surface.
hl.layer_rule({
    name = "waybar-frosted",
    match = { namespace = "^waybar$" },
    blur = true,
    ignore_alpha = 0.05,
})
hl.layer_rule({
    name = "waybar-status-frosted",
    match = { namespace = "^waybar-status-popup$" },
    blur = true,
    blur_popups = true,
    xray = false,
    ignore_alpha = 0.08,
    no_anim = true,
})
