# alias ll='ls -lha --color=always'
# alias ls='ls --color=always'
alias nv='nvim'
# alias rm='trash'
# alias do-rm='rm'
alias less='less -R' # Keeps colors in output

alias -s doc='xdg-open'
alias -s docx='xdg-open'
alias -s md='xdg-open'
alias -s pdf='xdg-open'
alias -s png='xdg-open'
alias -s jpg='xdg-open'
alias -s jar='java -jar'
alias -s html='xdg-open'

alias -s exe='wine'

# launch scripts → aliases
alias hmcl='bash $(find ${HOME}/.local/ -name "HMCL-*")'
alias logisim='java -jar /home/shelpam/.local/opt/logisim-generic-2.7.1.jar'
alias packettracer='env QT_QPA_PLATFORM=xcb packettracer --no-sandbox'

# Use pnpm instead of npm.
alias npm='pnpm'
alias npx='pnpm dlx'
