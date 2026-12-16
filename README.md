# ARA 229 · Mediação de Conflitos

![Demo do ARA 229](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 229">

**Sentar à mesa antes de virar briga: tensão por tema, viabilidade do acordo
e cláusulas prontas para discutir — tudo local e privado.**

O ARA 229 organiza disputas cotidianas (vizinhos, família, equipe, república):
cada parte registra pedidos com intensidade e flexibilidade, e a mesa devolve
onde há terreno comum, onde há impasse e um acordo em cláusulas numeradas —
incluindo reparação de dano, limites respeitados, canal único de comunicação
e revisão em 30 dias.

> ⚖️ **Ressalva honesta:** isto é organização da conversa, **não**
> aconselhamento jurídico nem mediação profissional. Disputas com violência,
> ameaça ou direitos indisponíveis pedem profissionais e órgãos competentes.

## O que faz

- Agrupa pedidos por tema e mede a **tensão** de cada um (importa muito ×
  cede pouco), sinalizando impasse quando alguém trata o tema como inegociável.
- Calcula a **viabilidade do acordo** (0–100) a partir de flexibilidade, temas
  compartilhados, impasses e limites declarados.
- Gera o **acordo em cláusulas**: reconhecimento, fatos aceitos, meio-termo
  testável por tema, reparação, limites, canal único e revisão em 30 dias.
- Aponta **riscos da conversa** (impasse, tensão alta, viabilidade baixa).
- **Mascara segredos** (`token=`, `senha:` etc.) que apareçam em qualquer
  texto de entrada — nunca ecoa o valor inteiro.
- Interface web grafite azul com a **mesa redonda das partes** e o acordo em
  cláusulas, servida só em `127.0.0.1:2290`.

## Demo (saída real, determinística e offline)

```console
$ ./bin/ara229 demo
Disputa: Barulho e uso da área comum do prédio
Partes à mesa: Moradora do 302, Morador do 401
Viabilidade do acordo: 74/100 — acordo provável

Temas (tensão 0–25):
  - horário de silêncio: tensão 12.0 · negociável com mediação e prazo de teste
  - reparação do dano: tensão 8.8 · terreno comum: há margem dos dois lados
  - reserva do salão: tensão 2.0 · pedido de uma parte só: ouvir e registrar

Acordo em cláusulas:
  1. As partes (Moradora do 302, Morador do 401) reconhecem a disputa “Barulho
     e uso da área comum do prédio” e concordam em resolvê-la por conversa
     registrada, sem retaliação.
  ...
  6. Reparação (reparação do dano): quem causou o dano apresenta orçamento ou
     plano de conserto em 7 dias; o custo é dividido como combinado por
     escrito antes do serviço começar.
  ...
  9. Revisão em 30 dias: o que funcionou vira regra permanente; o que não
     funcionou volta à mesa antes de qualquer sanção ou exposição pública.
```

![Print da interface](assets/print.png)

![Gráfico de tensão por tema](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```bash
./bin/ara229 demo                                # caso fictício offline
./bin/ara229 mediar exemplo/caso-exemplo.json    # seu caso em JSON
./bin/ara229 grafico assets/grafico.svg          # barras de tensão
./bin/ara229 serve                               # http://127.0.0.1:2290
make check                                       # testes + gráfico byte a byte
```

### Formato do caso

```json
{
  "disputa": "Barulho e uso da área comum do prédio",
  "fatos": ["Festa no salão terminou às 1h40 no sábado"],
  "partes": [
    {"nome": "Moradora do 302",
     "pedidos": [{"tema": "horário de silêncio", "posicao": "silêncio após as 22h",
                  "intensidade": 5, "flexibilidade": 2}],
     "limites": ["sem exposição no grupo do prédio"]}
  ]
}
```

`intensidade` e `flexibilidade` vão de 1 a 5. Temas com o mesmo nome nas
partes são cruzados na mesa.

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara229", "porta": 2290}` |
| `GET /api/demo` | caso fictício + resultado da mediação |
| `POST /api/mediar` | recebe o caso em JSON, devolve temas, cláusulas e riscos |

## Testes

```bash
make test    # unittest: núcleo, impasse, mascaramento, servidor
make check   # testes + grafico.svg conferido byte a byte + demo + exemplo
```

## Privacidade

Local e privado por desenho: o servidor escuta só em `127.0.0.1`, sem rede
externa, sem CDN e sem telemetria. Nenhum dado do caso sai da sua máquina;
segredos colados por engano são mascarados na saída.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
