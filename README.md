# Open-Meteo Local

Integração do Home Assistant para a previsão do [Open-Meteo](https://open-meteo.com/) com **os dias no seu fuso horário**.

A integração oficial do Open-Meteo pede os dados em UTC. Em fusos como o de Brasília (UTC−3) isso faz:
- o dia de hoje **sumir da previsão às 21h**;
- a chuva de cada dia ser somada de **21h a 21h**, e não de meia-noite a meia-noite.

Esta integração pede os dados no fuso do Home Assistant (ou outro que você escolher) e resolve as duas coisas.

## O que tem

- Previsão **diária** (até 16 dias) e **por hora** (até 384 h), no seu fuso.
- **Modelo escolhível:** "best match", ECMWF, GFS, ICON, GEM, Météo-France, UK Met Office, JMA.
- Probabilidade de chuva, mm, sensação térmica, vento e rajadas, UV, ponto de orvalho, pressão e nebulosidade.
- `clear-night` à noite em vez de "ensolarado".
- Se a API cair, mantém a última previsão boa por até 6 h em vez de ficar indisponível.
- Atributos extras: `sunrise`, `sunset` (de hoje), `model`, `forecast_days`, `observed_at`.
- Sem chave de API e sem custo.

## Instalação (HACS)

1. HACS → ⋮ → **Repositórios personalizados** → adicione `https://github.com/brunocpadua/ha-open-meteo-local`, categoria **Integração**.
2. Instale **Open-Meteo Local** e reinicie o Home Assistant.
3. **Configurações → Dispositivos e serviços → Adicionar integração → Open-Meteo Local**.

## Opções

| Opção | Padrão | Observação |
|---|---|---|
| Dias de previsão | 7 | 1–16. Depois de ~7–10 dias é só tendência. |
| Previsão por hora | 48 h | 24–384 h |
| Modelo | best match | Nem todo modelo cobre 16 dias (ICON ~7, ECMWF 15). Dias sem dado ficam ocultos. |
| Intervalo | 30 min | 10–180 min |
| Fuso horário | `auto` | `auto` = fuso do Home Assistant, ou um nome IANA (`America/Sao_Paulo`). |

Tudo pode ser mudado depois em **Configurar** na integração.

Dados meteorológicos por [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).
