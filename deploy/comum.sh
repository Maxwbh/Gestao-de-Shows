# Funções dos scripts de produção. Uso: . ./comum.sh (a partir de deploy/).

# Lê uma variável do .env sem executá-lo (valores podem ter espaços e símbolos).
valor() {
  local v
  v="$(grep -E "^$1=" .env 2>/dev/null | tail -n 1 | cut -d= -f2-)" || true
  printf '%s' "${v:-${2:-}}"
}

exige_env() {
  if [ ! -f .env ]; then
    echo "Falta deploy/.env. Copie de .env.exemplo e preencha (veja deploy/README.md)." >&2
    exit 1
  fi
}


# Grava ou troca uma variável no .env (o deploy.sh registra ali a versão no ar).
grava() {
  if grep -qE "^$1=" .env; then
    sed -i "s|^$1=.*|$1=$2|" .env
  else
    printf '%s=%s\n' "$1" "$2" >> .env
  fi
}
