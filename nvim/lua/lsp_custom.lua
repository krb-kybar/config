-- LSP and completion. Behaves like the original lsp-zero setup, using Neovim's built-in
-- vim.lsp.config() (Neovim 0.11+).

vim.diagnostic.config({
  virtual_text = true, -- Show errors inline at end of line
  signs = true,        -- Show signs in the gutter
  update_in_insert = false,
  underline = true,
  severity_sort = true,
  float = {
    border = 'rounded',
    source = true, -- Show the source of the diagnostic
    header = '',
    prefix = '',
  },
})

-- Every server gets nvim-cmp's completion capabilities.
vim.lsp.config('*', {
  capabilities = require('cmp_nvim_lsp').default_capabilities(),
})

vim.lsp.config('lua_ls', {
  settings = { Lua = { diagnostics = { globals = { 'vim' } } } },
})

vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(args)
    local bufnr = args.buf
    local function map(mode, lhs, rhs)
      vim.keymap.set(mode, lhs, rhs, { buffer = bufnr })
    end

    -- The same keys lsp-zero's default_keymaps() set.
    map('n', 'K', vim.lsp.buf.hover)
    map('n', 'gd', vim.lsp.buf.definition)
    map('n', 'gD', vim.lsp.buf.declaration)
    map('n', 'gi', vim.lsp.buf.implementation)
    map('n', 'go', vim.lsp.buf.type_definition)
    map('n', 'gr', vim.lsp.buf.references)
    map('n', 'gs', vim.lsp.buf.signature_help)
    map('n', '<F2>', vim.lsp.buf.rename)
    map({ 'n', 'x' }, '<F3>', function() vim.lsp.buf.format({ async = true }) end)
    map('n', '<F4>', vim.lsp.buf.code_action)
    map('n', 'gl', vim.diagnostic.open_float)
    map('n', '[d', function() vim.diagnostic.jump({ count = -1, float = true }) end)
    map('n', ']d', function() vim.diagnostic.jump({ count = 1, float = true }) end)

    -- Show the diagnostic under the cursor in a floating window on cursor hold.
    vim.api.nvim_create_autocmd('CursorHold', {
      group = vim.api.nvim_create_augroup('lsp_diagnostic_float_' .. bufnr, { clear = true }),
      buffer = bufnr,
      callback = function()
        vim.diagnostic.open_float(nil, {
          focusable = false,
          close_events = { 'BufLeave', 'CursorMoved', 'InsertEnter', 'FocusLost' },
          border = 'rounded',
          source = true,
          prefix = ' ',
          scope = 'cursor',
        })
      end,
    })
  end,
})

-- Mason installs these servers on first start; mason-lspconfig enables every installed server.
-- Not when headless (install.py's plugin sync), which would quit in the middle of the download.
local headless = vim.tbl_contains(vim.v.argv, '--headless')
require('mason').setup({})
require('mason-lspconfig').setup({
  ensure_installed = headless and {} or { 'clangd', 'pyright', 'lua_ls' },
})

-- Completion
local cmp = require('cmp')

cmp.setup({
  snippet = {
    expand = function(args) vim.fn['UltiSnips#Anon'](args.body) end,
  },
  window = {
    completion = cmp.config.window.bordered(),
    documentation = cmp.config.window.bordered(),
  },
  mapping = {
    ['<CR>'] = cmp.mapping.confirm({ select = false }),
    ['<C-p>'] = cmp.mapping.select_prev_item(),
    ['<C-n>'] = cmp.mapping.select_next_item(),
    ['<C-d>'] = cmp.mapping.scroll_docs(-4),
    ['<C-f>'] = cmp.mapping.scroll_docs(4),
    ['<C-Space>'] = cmp.mapping.complete(),
  },
  sources = {
    { name = 'nvim_lsp' },
    { name = 'ultisnips' },
    { name = 'buffer' },
  },
})
