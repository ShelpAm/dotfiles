vim.pack.add({ { src = "https://github.com/stevearc/overseer.nvim" } })

require("overseer").setup()

require("user.keymaps").map("n", "<F5>", "<cmd>OverseerRun<cr>", { desc = "Run Task Runner" })
require("user.keymaps").map("n", "<leader>tr", "<cmd>OverseerToggle<cr>", { desc = "Toggle Task Runner" })
