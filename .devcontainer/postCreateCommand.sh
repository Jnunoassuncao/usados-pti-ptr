#! /usr/bin/env bash
# shellcheck disable=SC2016
set -e

echo "Login no GitHub CLI"
gh auth login

echo 'eval "$(mise activate bash)"' >"/home/vscode/.bash_env"

# Instalar ferramentas
mise install

# Instalar hooks do pre-commit
mise x -- pre-commit install
mise x -- pre-commit install --hook-type commit-msg

# Obter sugestões do Django
wget -O ~/.django_bash_completion.sh https://github.com/django/django/raw/refs/heads/main/extras/django_bash_completion

# Ativar mise, starship e sugestões de vários programas na shell
{
  echo 'eval "$(mise activate bash)"'
  echo 'source <(mise completion bash --include-bash-completion-lib)'
  echo 'eval "$(starship init bash)"'
  echo 'source $HOME/.django_bash_completion.sh'
  echo 'eval "$(uv generate-shell-completion bash)"'
  echo 'eval "$(uvx --generate-shell-completion bash)"'
  echo 'eval "$(ruff generate-shell-completion bash)"'
  echo 'eval "$(taplo completions bash)"'
  echo 'eval "$(gitleaks completion bash)"'
  echo 'eval "$(starship completions bash)"'
  echo 'source <(curl -s https://raw.githubusercontent.com/Orange-OpenSource/hurl/refs/heads/master/completions/hurl.bash)'
  echo 'source <(curl -s https://raw.githubusercontent.com/Orange-OpenSource/hurl/refs/heads/master/completions/hurlfmt.bash)'
  echo 'source $HOME/.local/share/mise/installs/gcloud/latest/completion.bash.inc'
} >>~/.bashrc

# Setup do ambiente virtual Python
mise sync-env
