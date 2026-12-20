-- Neovim config, ported from github.com/kyb-ar/.dot (init.lua and lua/).

local cmd = vim.cmd
local o = vim.o
local opt = vim.opt

-- UltiSnips needs a Python 3 with pynvim. install.py creates this venv for it.
local venv_python = vim.fn.stdpath('data') .. '/venv/bin/python3'
if vim.fn.executable(venv_python) == 1 then
  vim.g.python3_host_prog = venv_python
end

require('plugins')
require('remap')
require('lsp_custom')

o.tabstop = 2
o.softtabstop = 0
o.expandtab = true
o.shiftwidth = 2
o.smarttab = true
o.swapfile = false
o.updatetime = 500 -- Show diagnostics after 500ms of cursor hold

opt.colorcolumn = '100'
opt.completeopt = { 'menu', 'menuone', 'noselect' }

require('telescope').setup {
  defaults = { mappings = { i = { ['<C-u>'] = false, ['<C-d>'] = false } } },
  extensions = {
    file_browser = {
      theme = 'ivy',
      hijack_netrw = true,
      mappings = { ['i'] = {}, ['n'] = {} },
    },
  },
}

pcall(require('telescope').load_extension, 'fzf')
pcall(require('telescope').load_extension, 'file_browser')

-- CMDs

pcall(cmd, [[colorscheme jellybeans]])
cmd [[
  function! CycleNumbering()
    if exists('+relativenumber')
      execute {
        \ '00': 'set relativenumber  | set number',
        \ '01': 'set norelativenumber  | set number',
        \ '10': 'set norelativenumber  | set nonumber',
        \ '11': 'set norelativenumber  | set number', }[&number . &relativenumber]
    else
      set number!
    endif
  endfunction
  nmap <leader>n :call CycleNumbering()<CR>
]]
