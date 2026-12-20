-- Plugins, managed by lazy.nvim. Same plugin set as the original packer config, except:
--   * lazy.nvim replaces packer.nvim, which is archived.
--   * lsp-zero is gone. Its v3 branch is built on the lspconfig setup() API that current
--     nvim-lspconfig and mason-lspconfig dropped; lua/lsp_custom.lua does the same job with
--     Neovim's own vim.lsp.config().
--   * cmp-buffer is added, because the 'buffer' completion source needs it.

local lazypath = vim.fn.stdpath('data') .. '/lazy/lazy.nvim'
if not (vim.uv or vim.loop).fs_stat(lazypath) then
  local out = vim.fn.system({
    'git', 'clone', '--filter=blob:none', '--branch=stable',
    'https://github.com/folke/lazy.nvim.git', lazypath,
  })
  if vim.v.shell_error ~= 0 then
    error('Failed to clone lazy.nvim:\n' .. out)
  end
end
vim.opt.rtp:prepend(lazypath)

require('lazy').setup({
  'christoomey/vim-tmux-navigator',
  'flazz/vim-colorschemes',
  {
    'SirVer/ultisnips',
    dependencies = { 'honza/vim-snippets' },
    init = function()
      -- Must be set before UltiSnips loads.
      vim.g.UltiSnipsExpandTrigger = '<tab>'
      vim.g.UltiSnipsJumpForwardTrigger = '<c-j>'
      vim.g.UltiSnipsJumpBackwardTrigger = '<c-k>'
    end,
  },
  'EvanQuan/vim-executioner',

  'tpope/vim-fugitive',
  'tpope/vim-rhubarb',

  -- LSP: mason installs the servers, nvim-lspconfig provides their default configs.
  'mason-org/mason.nvim',
  'mason-org/mason-lspconfig.nvim',
  'neovim/nvim-lspconfig',

  -- Completion
  'hrsh7th/nvim-cmp',
  'hrsh7th/cmp-nvim-lsp',
  'hrsh7th/cmp-buffer',
  'quangnguyen30192/cmp-nvim-ultisnips',

  {
    'nvim-telescope/telescope.nvim',
    dependencies = {
      'nvim-lua/plenary.nvim',
      'nvim-telescope/telescope-file-browser.nvim',
      {
        'nvim-telescope/telescope-fzf-native.nvim',
        build = 'make',
        cond = vim.fn.executable('make') == 1,
      },
    },
  },
}, {
  install = { colorscheme = { 'jellybeans', 'habamax' } },
  change_detection = { notify = false },
})
