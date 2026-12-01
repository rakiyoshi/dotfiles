return {
  {
    'saghen/blink.cmp',
    dependencies = {
      "rafamadriz/friendly-snippets",
    },
    event = {"InsertEnter", "CmdLineEnter"},
    version = "*",

    ---@module 'blink.cmp'
    ---@type blink.cmp.Config
    opts = {
      keymap = { preset = "default" },

      appearance = {
        use_nvim_cmp_as_default = true,
        nerd_font_variant = "mono",
      },

      completion = { documentation = { auto_show = true } },

      sources = {
        default = { "snippets", "lsp", "path", "buffer" }
      },

      fuzzy = {
        implementation = "prefer_rust_with_warning",
      },
    },
    opts_extend = { "sources.default" },
    config = function(_, opts)
      local path = vim.tbl_get(require("blink.cmp.config.fuzzy").default, "frecency", "path")
      if path and vim.fn.isdirectory(path) == 1 then
        -- An older Rust binary may have created an LMDB directory at this path.
        opts.fuzzy.frecency = { path = path .. ".v2" }
      end
      require("blink.cmp").setup(opts)
    end,
  },
}
