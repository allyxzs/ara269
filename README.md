# ARA 269 · Jovens em Rede

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo do ARA 269">

> **Projetos, estudo e protagonismo juvenil — a rede dos jovens, na sua máquina.**

O Jovens em Rede organiza os projetos de uma escola, coletivo ou comunidade:
quanto cada projeto avançou nas etapas e na meta, quantos jovens participam,
quantas horas de estudo foram investidas e quais projetos estão esfriando —
com um **índice de protagonismo** (0–100) que premia etapas conduzidas pelos
próprios jovens, não só números brutos. Tudo roda **local e privado**, só em
`127.0.0.1:2690`, sem conta, sem nuvem e sem mandar dado de nenhum jovem
para fora.

## O que ele faz

- **Cartões de projeto** com progresso de etapas, meta, participantes e estado
  (em movimento, esfriando, parado ou concluído), filtráveis por trilha.
- **Trilhas de aprendizagem** agregadas: projetos, jovens, horas de estudo e
  protagonismo médio por trilha (território, criação digital, estudo…).
- **Alertas** de projetos sem movimento há 10+ dias, já com a próxima etapa
  registrada — para retomar antes de esfriar de vez.
- **Índice de protagonismo** transparente: 45% etapas, 30% meta, 15% horas de
  estudo e 10% participantes (com tetos, para projeto grande não esmagar o pequeno).
- Segredos colados por engano em campos livres são **mascarados** na saída.

## Demo (saída real, dados fictícios)

```text
ARA 269 · Jovens em Rede — projetos, estudo e protagonismo juvenil
Referência: 2026-12-16 (demo offline, dados fictícios)
Projetos: 6 · participantes: 99 · horas de estudo: 145 · protagonismo médio: 65.7/100
Em movimento: 3 · concluídos: 1

Projetos (por protagonismo):
   87.4  Mutirão da Praça [território] — etapas 6/6 (100%), meta 100%, 26 jovens, concluído
   78.0  Clube de Robótica [criação digital] — etapas 8/10 (80%), meta 75%, 12 jovens, em movimento
   76.3  Horta da Escola [território] — etapas 6/8 (75%), meta 80%, 18 jovens, em movimento
   70.6  Time de Futsal Misto [estudo] — etapas 7/9 (78%), meta 73%, 20 jovens, em movimento
   45.4  Círculo de Leitura [estudo] — etapas 4/10 (40%), meta 40%, 14 jovens, parado
   36.7  Rádio do Bairro [criação digital] — etapas 4/12 (33%), meta 38%, 9 jovens, esfriando

Trilhas:
  criação digital: 2 projetos, 21 jovens, 65h de estudo, protagonismo médio 57.4
  estudo: 2 projetos, 34 jovens, 40h de estudo, protagonismo médio 58.0
  território: 2 projetos, 44 jovens, 40h de estudo, protagonismo médio 81.8

Alertas (projetos esfriando ou parados):
  ! Círculo de Leitura: 25 dias sem movimento — próxima etapa: escolher o próximo livro
  ! Rádio do Bairro: 14 dias sem movimento — próxima etapa: gravar episódio 10
```

## A página

![print da interface](assets/print.png)

Dashboard escuro roxo profundo com lima neon, vidro fosco, pílulas de trilha
e o protagonismo médio em número grande.

## Gráfico

![gráfico de protagonismo](assets/grafico.svg)

Gerado pelo próprio código (`./bin/ara269 grafico`), byte a byte determinístico.

## Como rodar

Pré-requisito: Python 3.10+ (só biblioteca padrão, zero dependências).

```bash
./bin/ara269 demo                        # relatório da demo offline
./bin/ara269 analisar exemplo/projetos.json
./bin/ara269 serve                       # http://127.0.0.1:2690
./bin/ara269 grafico assets/grafico.svg
make check                               # testes + gráfico + demo + exemplo
```

### Formato da entrada

```json
{"projetos": [{"nome": "Horta da Escola", "area": "meio ambiente",
  "trilha": "território", "participantes": 18, "horas_estudo": 32,
  "meta": 120, "alcancado": 96, "etapas_total": 8, "etapas_feitas": 6,
  "dias_sem_movimento": 2, "proxima_etapa": "colheita e feira"}]}
```

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara269", "porta": 2690}` |
| `GET /api/demo` | relatório completo da demo em JSON |
| `POST /api/analisar` | mesmo formato da entrada acima → relatório em JSON |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem núcleo (estados, trilhas, alertas, tetos, mascaramento), demo e
gráfico determinísticos e o servidor (health, demo, POST, erro 400).

## Privacidade

Servidor só em `127.0.0.1`, sem rede externa, sem CDN, sem telemetria.
Nomes da demo são fictícios. Se você registrar jovens de verdade, os dados
ficam no seu arquivo JSON, na sua máquina — trate-os com o cuidado que
dados de menores merecem e compartilhe só o que tiver autorização para isso.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
