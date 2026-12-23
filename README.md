# Bosses do Dimensian

Site com a chance de cada boss do RubinOT aparecer no servidor Dimensian, dia a dia, e o levantamento de aparições nos outros mundos abertos. Cada boss tem link para a página dele no otbosstracker. Fernfang e The Mean Masher, que não existem lá, abrem na TibiaWiki BR.

## Ver o site

No ar: https://vitorjapa.github.io/bosses-asterian-iii/

No seu computador:

```
python -m http.server 8765 --directory site
```

Abra http://localhost:8765. O site é estático e precisa de um servidor: abrir o `index.html` direto do disco não carrega os dados.

## Arquivos

| Caminho | O que é |
|---|---|
| `index.html` | Leva o endereço principal do GitHub Pages para `site/` |
| `site/` | Página e dados já calculados (`projecao.json`, `mundos.json`, `meta.json`) |
| `atualizar.py` | Refaz as chances e grava os dados em `site/` |
| `coletar.js` | Lê as mortes na página do boss tracker do rubinottools |
| `site/calculo.js` | O mesmo cálculo, refeito no navegador a cada visita |
| `site/eventos.json` | Histórico de mortes por boss e mundo, em minutos desde 01/01/2026 |
| `planilhas/` | Levantamento e projeção em Excel, retrato de 17/12/2026 às 14:30 |

## Atualizar os dados

```
pip install -r requirements.txt
python atualizar.py              # usa só o otbosstracker
python atualizar.py novos.json   # inclui as mortes lidas no rubinottools
```

Para gerar o `novos.json`:

1. Abra https://www.rubinottools.com/boss-tracker e escolha o mundo "Todos".
2. Troque `__DESDE__` no `coletar.js` por uma data (AAAA-MM-DD) e rode o código no console do navegador.
3. Salve o resultado como `novos.json`.

## O que se atualiza sozinho

A cada visita, a página busca as mortes no otbosstracker (só a data da morte) e refaz as chances. O rubinottools não aceita leitura por outros sites, então os bosses que só ele cobre dependem de rodar o `atualizar.py` com um `novos.json` e enviar os arquivos de `site/`.

O cálculo existe em `atualizar.py` e `site/calculo.js`: ao mudar um, mude o outro.

## Como a chance é calculada

O cálculo usa os intervalos entre mortes de cada boss nos mundos com histórico e o tempo desde a última morte. No Dimensian, são 4.000 simulações por boss, com um desconto para as mortes que ninguém registra em servidor novo. Gaz'haragoth (dias 1 e 15) tem data fixa. Todos os horários são de Brasília.

## Tirar ou devolver bosses

Os nomes em `ocultos`, no começo do `site/eventos.json`, não aparecem no site. O histórico deles continua guardado. Para devolver um boss, apague o nome da lista e rode o `atualizar.py`.

## Quando um mundo abre ou fecha

A chave `mundos`, no começo do `site/eventos.json`, diz qual é o mundo da página inicial (`principal`), quais são do mesmo tipo dele (`instancia`) e as datas de abertura e fechamento. Mundos fechados saem das listas. O Dimensian abriu em 23/12/2026, na fusão dos Asterian, e é tratado como novo. O horário de abertura (12:00) é uma estimativa.

## Fontes

[rubinottools.com](https://www.rubinottools.com/boss-tracker) e [otbosstracker.com](https://otbosstracker.com/). Projeto de fã, sem ligação com o RubinOT ou a CipSoft.
