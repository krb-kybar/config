local kmap = vim.keymap.set
local builtin = require('telescope.builtin')

kmap('n', '<leader>sf', builtin.find_files, { desc = '[S]earch [F]iles' })
kmap('n', '<leader>sh', builtin.help_tags, { desc = '[S]earch [H]elp' })
kmap('n', '<leader>sw', builtin.grep_string, { desc = '[S]earch current [W]ord' })
kmap('n', '<leader>sg', builtin.live_grep, { desc = '[S]earch by [G]rep' })
kmap('n', '<leader>sd', builtin.diagnostics, { desc = '[S]earch [D]iagnostics' })
kmap('n', '<leader>sb', builtin.buffers, { desc = '[S]earch [B]uffers' })

kmap('n', '<leader>f', function() vim.lsp.buf.format() end, { desc = '[F]ormat code' })

-- UltiSnips triggers are set in lua/plugins.lua; they must be set before the plugin loads.
