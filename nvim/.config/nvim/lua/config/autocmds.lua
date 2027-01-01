-- Autocmds are automatically loaded on the VeryLazy event
-- Default autocmds that are always set: https://github.com/LazyVim/LazyVim/blob/main/lua/lazyvim/config/autocmds.lua
--
-- Add any additional autocmds here
-- with `vim.api.nvim_create_autocmd`
--
-- Or remove existing autocmds by their group name (which is prefixed with `lazyvim_` for the defaults)
-- e.g. vim.api.nvim_del_augroup_by_name("lazyvim_wrap_spell")

-- Greek input in Typst files. Keep the system layout on US and press Ctrl-^
-- in insert mode to toggle Greek; normal-mode commands keep working.
-- Accents: ";" then a vowel. Setting 'keymap' turns it on, so reset iminsert.
vim.api.nvim_create_autocmd("FileType", {
  pattern = "typst",
  callback = function()
    vim.opt_local.keymap = "greek_utf-8"
    vim.opt_local.iminsert = 0
    vim.opt_local.imsearch = -1
  end,
})
