vim.pack.add({
    {
        src = 'https://github.com/nvim-neo-tree/neo-tree.nvim',
        version = vim.version.range('3')
    },
    -- dependencies
    "https://github.com/nvim-lua/plenary.nvim",
    "https://github.com/MunifTanjim/nui.nvim",
    -- optional, but recommended
    "https://github.com/nvim-tree/nvim-web-devicons",
})

require('neo-tree').setup({
    close_if_last_window = true, -- Close Neo-tree if it is the last window left in the tab
    popup_border_style = "",
    enable_git_status = true,
    enable_diagnostics = true,
    sort_case_insensitive = false, -- used when sorting files and directories in the tree
    sort_function = nil,           -- use a custom function for sorting files and directories in the tree
    -- sort_function = function (a,b)
    --       if a.type == b.type then
    --           return a.path > b.path
    --       else
    --           return a.type > b.type
    --       end
    --   end , -- this sorts files and directories descendantly
    default_component_configs = {
        container = {
            enable_character_fade = true
        },
        indent = {
            indent_size = 4,
            padding = 1, -- extra padding on left hand side
            -- indent guides
            with_markers = true,
            indent_marker = "│",
            last_indent_marker = "└",
            highlight = "NeoTreeIndentMarker",
            -- expander config, needed for nesting files
            with_expanders = nil, -- if nil and file nesting is enabled, will enable expanders
            expander_collapsed = "",
            expander_expanded = "",
            expander_highlight = "NeoTreeExpander",
        },
        icon = {
            folder_closed = "",
            folder_open = "",
            folder_empty = "",
            provider = function(icon, node, state) -- default icon provider utilizes nvim-web-devicons if available
                if node.type == "file" or node.type == "terminal" then
                    local success, web_devicons = pcall(require, "nvim-web-devicons")
                    local name = node.type == "terminal" and "terminal" or node.name
                    if success then
                        local devicon, hl = web_devicons.get_icon(name)
                        icon.text = devicon or icon.text
                        icon.highlight = hl or icon.highlight
                    end
                end
            end,
            -- The next two settings are only a fallback, if you use nvim-web-devicons and configure default icons there
            -- then these will never be used.
            default = "*",
            highlight = "NeoTreeFileIcon",
            use_filtered_colors = true, -- Whether to use a different highlight when the file is filtered (hidden, dotfile, etc.).
        },
        modified = {
            symbol = "[+]",
            highlight = "NeoTreeModified",
        },
        name = {
            trailing_slash = false,
            use_filtered_colors = true,
            use_git_status_colors = true,
            highlight = "NeoTreeFileName",
        },
        git_status = {
            symbols = {
                -- Change type
                added     = "", -- or "✚", but this is redundant info if you use git_status_colors on the name
                modified  = "", -- or "", but this is redundant info if you use git_status_colors on the name
                deleted   = "✖", -- this can only be used in the git_status source
                renamed   = "", -- this can only be used in the git_status source
                -- Status type
                untracked = "?", -- 
                ignored   = "",
                unstaged  = "󰄱",
                staged    = "",
                conflict  = "",
            }
        },
        symlink_target = {
            enabled = true,
        },
    },
    window = {
        position = "left",
        width = 40,
        mapping_options = {
            noremap = true,
            nowait = true,
        },
        mappings = {
            --["<tab>"] = {
            --  "toggle_node",
            --  nowait = true,
            --},
            ["<"] = "prev_source",
            ["<2-LeftMouse>"] = "open",
            ["<Cr>"] = "open",
            ["<Esc>"] = "revert_preview",
            ["<Tab>"] = 'open',
            ["<C-s>"] = 'none',
            [">"] = "next_source",
            ["?"] = "show_help",
            ["A"] = "add_directory", -- also accepts the optional config.show_path option like "add". this also supports BASH style brace expansion.
            -- ["C"] = "close_node",
            ["P"] = { "toggle_preview", config = { use_float = true } },
            ["R"] = "refresh",
            ["S"] = "open_split",
            ["a"] = {
                "add",
                -- this command supports BASH style brace expansion ("x{a,b,c}" -> xa,xb,xc). see `:h neo-tree-file-actions` for details
                -- some commands may take optional config options, see `:h neo-tree-mappings` for details
                config = {
                    show_path = "none" -- "none", "relative", "absolute"
                }
            },
            ['b'] = "none",
            ["c"] = "copy", -- takes text input for destination, also accepts the optional config.show_path option like "add":
            -- ["c"] = {
            --  "copy",
            --  config = {
            --    show_path = "none" -- "none", "relative", "absolute"
            --  }
            --}
            ["d"] = "delete",
            ["l"] = "focus_preview",
            ["m"] = "move", -- takes text input for destination, also accepts the optional config.show_path option like "add".
            ["p"] = "paste_from_clipboard",
            ["q"] = "close_window",
            ["r"] = "rename",
            ["s"] = "open_vsplit",
            -- ["S"] = "split_with_window_picker",
            -- ["s"] = "vsplit_with_window_picker",
            ["t"] = "open_tabnew",
            -- ["t"] = "open_tab_drop",
            ["w"] = "none",
            -- ["w"] = "open_with_window_picker",
            --["P"] = "toggle_preview", -- enter preview mode, which shows the current node without focusing
            ["x"] = "cut_to_clipboard",
            ["y"] = "copy_to_clipboard",
            ["z"] = "close_all_nodes",
            --["Z"] = "expand_all_nodes",
        }
    },
    nesting_rules = {},
    filesystem = {
        filtered_items = {
            visible = false, -- when true, they will just be displayed differently than normal items
            hide_dotfiles = false,
            hide_gitignored = false,
            hide_hidden = false, -- only works on Windows for hidden files/directories
            hide_by_name = {
                --"node_modules"
            },
            hide_by_pattern = {
                -- uses glob style patterns
                --"*.meta",
                --"*/src/*/tsconfig.json",
            },
            always_show = {
                -- remains visible even if other settings would normally hide it
                ".gitignored",
            },
            never_show = {
                -- remains hidden even if visible is toggled to true, this overrides always_show
                ".DS_Store",
                "thumbs.db"
            },
            never_show_by_pattern = {
                -- uses glob style patterns
                --".null-ls_*",
            },
        },
        bind_to_cwd = false,
        follow_current_file = { enabled = true }, -- This will find and focus the file in the active buffer every
        -- time the current file is changed while the tree is open.
        group_empty_dirs = false,                 -- when true, empty folders will be grouped together
        hijack_netrw_behavior = "open_default",   -- netrw disabled, opening a directory opens neo-tree
        -- in whatever position is specified in window.position
        -- "open_current",  -- netrw disabled, opening a directory opens within the
        -- window like netrw would, regardless of window.position
        -- "disabled",    -- netrw left alone, neo-tree does not handle opening dirs
        use_libuv_file_watcher = true, -- This will use the OS level file watchers to detect changes
        -- instead of relying on nvim autocmd events.
        window = {
            mappings = {
                ["."] = "set_root",
                ["/"] = "fuzzy_finder",
                ["<c-x>"] = "clear_filter",
                ["D"] = "fuzzy_finder_directory",
                ["H"] = "toggle_hidden",
                ["[g"] = "prev_git_modified",
                ["]g"] = "next_git_modified",
                ["f"] = "filter_on_submit",
            }
        }
    },
    buffers = {
        follow_current_file = { enabled = true }, -- This will find and focus the file in the active buffer every
        -- time the current file is changed while the tree is open.
        group_empty_dirs = true,                  -- when true, empty folders will be grouped together
        show_unloaded = true,
        window = {
            mappings = {
                ["."] = "set_root",
                ["<bs>"] = "navigate_up",
                ["bd"] = "buffer_delete",
            }
        },
    },
    git_status = {
        window = {
            position = "float",
            mappings = {
                ["A"]  = "git_add_all",
                ["ga"] = "git_add_file",
                ["gc"] = "git_commit",
                ["gg"] = "git_commit_and_push",
                ["gp"] = "git_push",
                ["gr"] = "git_revert_file",
                ["gu"] = "git_unstage_file",
            }
        }
    }
})


vim.keymap.set('n', '<leader>e', '<Cmd>Neotree source=filesystem toggle=true<Cr>',
    { desc = 'Neo-tree: toggle', silent = true })


-- vim.pack.add({
--     { src = 'https://github.com/nvim-tree/nvim-web-devicons' }, -- optional
--     { src = 'https://github.com/nvim-tree/nvim-tree.lua' },
-- })
--
-- vim.g.loaded_netrw = 1
-- vim.g.loaded_netrwPlugin = 1
-- vim.opt.termguicolors = true
--
-- require('nvim-tree').setup({
--     auto_reload_on_write = true,
--     disable_netrw = true,
--     hijack_cursor = true,
--     hijack_netrw = true,
--     hijack_unnamed_buffer_when_opening = false,
--     on_attach = 'default',
--     prefer_startup_root = true,
--     reload_on_bufenter = true,
--     respect_buf_cwd = true,
--     root_dirs = {},
--     select_prompts = false,
--     sort = {
--         sorter = "name",
--         folders_first = false,
--     },
--     sync_root_with_cwd = true,
--     view = {
--         centralize_selection = true,
--         cursorline = true,
--         debounce_delay = 15,
--         side = "left",
--         preserve_window_proportions = true,
--         number = false,
--         relativenumber = false,
--         signcolumn = "auto",
--         width = {
--             min = 30,
--             max = 50
--         },
--         -- mappings = {
--         --   custom_only = false,
--         --   list = {
--         --     -- user mappings go here
--         --   },
--         -- },
--         float = {
--             enable = true,
--             quit_on_focus_loss = true,
--             open_win_config = {
--                 relative = "editor",
--                 border = "rounded",
--                 width = 40,
--                 height = 40,
--                 row = 1,
--                 col = 1,
--             },
--         },
--     },
--     renderer = {
--         add_trailing = false,
--         group_empty = true,
--         full_name = false,
--         highlight_diagnostics = "none",
--         highlight_git = "name",
--         highlight_modified = "none",
--         highlight_opened_files = "none",
--         hidden_display = "none",
--         indent_width = 2,
--         indent_markers = {
--             enable = true,
--             inline_arrows = true,
--             icons = {
--                 corner = "└",
--                 edge = "│",
--                 item = "│",
--                 bottom = "─",
--                 none = " ",
--             },
--         },
--         icons = {
--             webdev_colors = true,
--             git_placement = "before",
--             modified_placement = "after",
--             padding = " ",
--             symlink_arrow = " ➛ ",
--             show = {
--                 file = true,
--                 folder = true,
--                 folder_arrow = true,
--                 git = false,
--                 modified = false,
--             },
--             glyphs = {
--                 default = "",
--                 symlink = "",
--                 bookmark = "󰆤",
--                 modified = "●",
--                 folder = {
--                     arrow_closed = "",
--                     arrow_open = "",
--                     default = "",
--                     open = "",
--                     empty = "",
--                     empty_open = "",
--                     symlink = "",
--                     symlink_open = "",
--                 },
--                 git = {
--                     unstaged = "✗",
--                     staged = "✓",
--                     unmerged = "",
--                     renamed = "➜",
--                     untracked = "★",
--                     deleted = "",
--                     ignored = "◌",
--                 },
--             },
--         },
--         root_folder_label = ":~:s?$?/..?",
--         special_files = {
--             -- ".gitignore",
--             "Cargo.toml",
--             "Makefile",
--             "README.md",
--             "readme.md",
--         },
--         symlink_destination = true,
--     },
--     hijack_directories = {
--         enable = true,
--         auto_open = true,
--     },
--     update_focused_file = {
--         enable = true,
--         update_root = true, -- TODO 我想找到最合适的，目前还没找到。
--         ignore_list = {},
--     },
--     diagnostics = {
--         enable = false,
--         show_on_dirs = true,
--         show_on_open_dirs = false,
--         debounce_delay = 50,
--         severity = {
--             min = vim.diagnostic.severity.HINT,
--             max = vim.diagnostic.severity.ERROR,
--         },
--         icons = {
--             hint = "",
--             info = "",
--             warning = "",
--             error = "",
--         },
--     },
--     filters = {
--         git_ignored = false,
--         dotfiles = false,
--         git_clean = false,
--         no_buffer = false,
--         custom = {},
--         exclude = {},
--     },
--     filesystem_watchers = {
--         enable = true,
--         debounce_delay = 50,
--         ignore_dirs = {},
--     },
--     git = {
--         enable = true,
--         show_on_dirs = true,
--         show_on_open_dirs = true,
--         disable_for_dirs = {},
--         timeout = 400,
--     },
--     modified = {
--         enable = false,
--         show_on_dirs = true,
--         show_on_open_dirs = true,
--     },
--     actions = {
--         use_system_clipboard = true,
--         change_dir = {
--             enable = true,
--             global = false,
--             restrict_above_cwd = false,
--         },
--         expand_all = {
--             max_folder_discovery = 300,
--             exclude = {},
--         },
--         file_popup = {
--             open_win_config = {
--                 col = 1,
--                 row = 1,
--                 relative = "cursor",
--                 border = "shadow",
--                 style = "minimal",
--             },
--         },
--         open_file = {
--             quit_on_open = false,
--             resize_window = true,
--             window_picker = {
--                 enable = true,
--                 picker = "default",
--                 chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890",
--                 exclude = {
--                     filetype = { "notify", "packer", "qf", "diff", "fugitive", "fugitiveblame" },
--                     buftype = { "nofile", "terminal", "help" },
--                 },
--             },
--         },
--         remove_file = {
--             close_window = true,
--         },
--     },
--     trash = {
--         cmd = "gio trash",
--     },
--     live_filter = {
--         prefix = "[FILTER]: ",
--         always_show_folders = true,
--     },
--     tab = {
--         sync = {
--             open = false,
--             close = false,
--             ignore = {},
--         },
--     },
--     notify = {
--         threshold = vim.log.levels.INFO,
--         absolute_path = true,
--     },
--     ui = {
--         confirm = {
--             remove = true,
--             trash = true,
--         },
--     },
--     experimental = {},
--     log = {
--         enable = false,
--         truncate = false,
--         types = {
--             all = false,
--             config = false,
--             copy_paste = false,
--             dev = false,
--             diagnostics = false,
--             git = false,
--             profile = false,
--             watcher = false,
--         },
--     },
-- })
--
-- local api = require("nvim-tree.api")
-- local function opts(desc)
--     return { desc = "nvim-tree: " .. desc, noremap = true, silent = true }
-- end
-- vim.keymap.set("n", "<leader>e", api.tree.toggle, opts('toggle'))
--
-- -- Auto close: close the tab/nvim when nvim-tree is the last window.
-- -- See: https://github.com/nvim-tree/nvim-tree.lua/wiki/Auto-Close.
-- vim.api.nvim_create_autocmd("QuitPre", {
--     callback = function()
--         local tree_wins = {}
--         local floating_wins = {}
--         local wins = vim.api.nvim_list_wins()
--         for _, w in ipairs(wins) do
--             local bufname = vim.api.nvim_buf_get_name(vim.api.nvim_win_get_buf(w))
--             if bufname:match("NvimTree_") ~= nil then
--                 table.insert(tree_wins, w)
--             end
--             if vim.api.nvim_win_get_config(w).relative ~= '' then
--                 table.insert(floating_wins, w)
--             end
--         end
--         if 1 == #wins - #floating_wins - #tree_wins then
--             -- Should quit, so we close all invalid windows.
--             for _, w in ipairs(tree_wins) do
--                 vim.api.nvim_win_close(w, true)
--             end
--         end
--     end
-- })
