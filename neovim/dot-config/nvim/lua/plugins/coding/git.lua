vim.pack.add({
    'https://github.com/lewis6991/gitsigns.nvim',

    'https://github.com/nvim-lua/plenary.nvim',
    'https://github.com/sindrets/diffview.nvim',

    'https://github.com/NeogitOrg/neogit',
})

require('gitsigns').setup({
    current_line_blame = false,
    current_line_blame_opts = {
        virt_text = true,
        virt_text_pos = 'eol', -- 'eol' | 'overlay' | 'right_align'
        delay = 0,
        ignore_whitespace = false,
        virt_text_priority = 100,
        use_focus = true,
    },
})

require('diffview').setup({})
require('neogit').setup({
    integrations = {
        diffview = true,
    },
})

-- Fill in each key and uncomment the mappings you want to enable.
-- vim.keymap.set('n', '', '<cmd>Neogit<cr>', { desc = 'Git status' })
-- vim.keymap.set('n', '', '<cmd>DiffviewOpen<cr>', { desc = 'Git diff' })
-- vim.keymap.set('n', '', '<cmd>DiffviewFileHistory %<cr>', { desc = 'Git file history' })
-- vim.keymap.set('n', '', '<cmd>DiffviewClose<cr>', { desc = 'Close Git diff' })
-- vim.keymap.set('n', '', '<cmd>Gitsigns preview_hunk<cr>', { desc = 'Preview Git hunk' })
-- vim.keymap.set('n', '', '<cmd>Gitsigns stage_hunk<cr>', { desc = 'Stage Git hunk' })
vim.keymap.set('n', '<leader>tb', '<cmd>Gitsigns toggle_current_line_blame<cr>', { desc = 'Toggle Git blame' })
