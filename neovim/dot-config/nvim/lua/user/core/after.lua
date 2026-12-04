local function set_reference_highlights()
    -- Leave the foreground unset so CursorLine does not override word highlights.
    vim.api.nvim_set_hl(0, 'CursorLine', { bg = '#e9e9eb' })
    -- Muted reference colors with more contrast against the current line.
    local reference_colors = {
        IlluminatedWordText = '#d9dce1',
        IlluminatedWordRead = '#d9dce1',
        IlluminatedWordWrite = '#e3d7df',
    }
    for group, color in pairs(reference_colors) do
        vim.api.nvim_set_hl(0, group, { bg = color })
    end
end

vim.api.nvim_create_autocmd('ColorScheme', {
    group = vim.api.nvim_create_augroup('UserReferenceHighlights', { clear = true }),
    callback = set_reference_highlights,
})
set_reference_highlights()

-- [[deprecated]]
-- require('user.core.autocmds.statuscolumn')

require('user.core.afters.format-on-save')
require('user.core.afters.markdown-textwidth-80')
require('user.core.afters.tmux-integration')
