return {
    root_dir = function(bufnr, on_dir)
        local root = vim.fs.root(bufnr, { '.marksman.toml', '.git' })
        local resolved = root and (vim.uv.fs_realpath(root) or root)
        local home = vim.uv.fs_realpath(vim.env.HOME) or vim.env.HOME
        if resolved and resolved ~= home and resolved ~= '/' then
            on_dir(root)
        end
    end,
    workspace_required = true,
}
