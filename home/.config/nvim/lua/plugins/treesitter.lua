return {
  {
    "nvim-treesitter/nvim-treesitter",
    -- The main branch removed nvim-treesitter.configs.
    branch = "master",
    build = ":TSUpdate",
    dependencies = {
      "nvim-treesitter/nvim-treesitter-textobjects",
    },
    main = "nvim-treesitter.configs",
    opts = {
      auto_install = true,
      highlight = { enable = true },
      indent = { enable = true },
    },
  },
  {
    "nvim-treesitter/nvim-treesitter-textobjects",
    branch = "master",
    event = "CursorMoved",
  }
}
