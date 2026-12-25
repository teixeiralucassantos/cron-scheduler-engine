# Cron Scheduler Engine

Parser de **expressões cron de 5 campos** (minuto, hora, dia do mês,
mês, dia da semana) implementado do zero — suporta curinga (`*`),
listas (`1,3,5`), intervalos (`1-5`) e passos (`*/15`, `0-10/2`) — mais
um **scheduler** que executa jobs recorrentes sem repetir execução
dentro do mesmo minuto.

## Problema resolvido

Agendar tarefas recorrentes (relatórios diários, limpeza de cache,
sincronizações) exige interpretar a sintaxe cron corretamente,
inclusive sua regra menos intuitiva: quando tanto o dia do mês quanto
o dia da semana são restritos (nenhum é `*`), a correspondência é por
**OU**, não por E — `0 9 1 * 1` dispara tanto no dia 1 do mês quanto
toda segunda-feira, não apenas quando as duas condições coincidem.

## Funcionalidades

- **`parse_field`** (`field.py`): interpreta um campo cron isolado em
  todas as suas formas (curinga, lista, intervalo, passo, e
  combinações como `1,5-7,20`), validando limites e lançando
  `InvalidCronFieldError` em caso de sintaxe inválida.
- **`CronExpression`** (`expression.py`): junta os 5 campos, implementa
  `matches(momento)` com a semântica OU correta para dia/dia-da-semana,
  e `next_run_after(momento)` busca minuto a minuto a próxima execução.
- **`Scheduler`** (`scheduler.py`): mantém jobs nomeados e executa, a
  cada `tick(agora)`, os que combinam com o minuto atual — com dedupe
  por minuto, para não disparar duas vezes se `tick` for chamado mais
  de uma vez no mesmo minuto.

## Arquitetura

```
src/cron_scheduler/
├── field.py          # parser de um campo cron isolado
├── expression.py         # expressao completa de 5 campos
└── scheduler.py              # execucao recorrente de jobs
```

Zero dependências.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```python
from datetime import datetime
from cron_scheduler import Scheduler

scheduler = Scheduler()
scheduler.add_job("relatorio-diario", "0 9 * * *", lambda: gerar_relatorio())
scheduler.add_job("limpeza-cache", "*/30 * * * *", lambda: limpar_cache())

# chamado periodicamente (ex.: a cada minuto por um loop externo):
scheduler.tick(datetime.now())
```

## Testes

```bash
pytest
```

Os testes cobrem cada forma de campo cron (curinga, lista, intervalo,
passo, combinações, valores fora do intervalo, sintaxe inválida), a
expressão completa incluindo explicitamente a semântica OU entre dia
do mês e dia da semana (confirmando que `0 9 1 * 0` dispara tanto no
dia 1 quanto toda segunda-feira, mas não num dia qualquer que não seja
nenhum dos dois), a busca da próxima execução pulando para o dia
seguinte quando o horário do dia já passou, e o scheduler incluindo o
caso crítico de não executar o mesmo job duas vezes dentro do mesmo
minuto mesmo chamado múltiplas vezes.

## Limitações conhecidas

- Convenção de dia da semana usa `datetime.weekday()` (0 = segunda),
  diferente da convenção POSIX tradicional (0 = domingo) — documentado
  explicitamente para evitar confusão ao integrar com outro sistema.
- `next_run_after` busca minuto a minuto (não calcula analiticamente),
  o que é suficiente para o horizonte de até ~1 ano suportado, mas não
  seria a abordagem mais eficiente para buscas muito distantes no
  futuro.

## Licença

MIT — ver [LICENSE](LICENSE).
