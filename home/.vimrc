set nocompatible
set encoding=utf-8
set fileencodings=utf-8,iso-2022-jp,euc-jp,sjis

filetype plugin indent on
syntax enable

set autoindent expandtab smarttab tabstop=4 shiftwidth=4
set backspace=indent,eol,start
set number laststatus=2
set mouse=a
colorscheme industry

if has('persistent_undo')
  set undodir=~/.vim/undo
  set undofile
endif

if filereadable(expand('~/.vimrc_local'))
  source ~/.vimrc_local
endif
