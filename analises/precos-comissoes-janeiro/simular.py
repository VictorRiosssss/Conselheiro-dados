from decimal import Decimal as D
from pathlib import Path
import json,csv

P=Path('/opt/data/conselheiro-dados/analises/precos-comissoes-janeiro')
P.mkdir(parents=True,exist_ok=True)
# Base monetária hipotética, não preço observado de cliente.
base=D('100000')
reajuste=D('0.15')
# Referência histórica de custo de produto em contexto/diagnostico-2026-11.md.
custo_base_pct=D('0.49')
custo=base*custo_base_pct
outras={'gerente_comercial':D('0.02'),'Victor':D('0.015'),'supervisor_montagem':D('0.01'),'tecnico':D('0.01')}
outros_pct=sum(outras.values(),D(0))
comissao_atual=D('0.03')
sistema_novo=base*(1+reajuste)
def resultado(preco,comissao_pct):
 vendedor=preco*comissao_pct
 demais=preco*outros_pct
 saldo=preco-custo-vendedor-demais
 return {'preco':preco,'custo_produto':custo,'pct_vendedor':comissao_pct,'comissao_vendedor':vendedor,'outras_comissoes':demais,'total_comissoes':vendedor+demais,'saldo_antes_impostos_fixos_encargos_adicionais':saldo,'margem_saldo_pct':saldo/preco*100}
atual=resultado(base,comissao_atual)
# Exemplos internos às faixas, evitando escolher entre os cortes sobrepostos de 10% e 20%.
casos=[('Só reajuste do sistema',D('0'),D('0.03')),('Exemplo na faixa de 4%',D('0.15'),D('0.04')),('Exemplo na faixa de 5%',D('0.25'),D('0.05')),('A partir de 30%',D('0.30'),D('0.06'))]
rows=[]
for label,extra,pct in casos:
 r=resultado(sistema_novo*(1+extra),pct)
 r.update({'cenario':label,'acrescimo_sobre_sistema_novo_pct':extra*100,'aumento_preco_vs_base_pct':(r['preco']/base-1)*100,'ganho_saldo_vs_atual':r['saldo_antes_impostos_fixos_encargos_adicionais']-atual['saldo_antes_impostos_fixos_encargos_adicionais'],'ganho_margem_pp':r['margem_saldo_pct']-atual['margem_saldo_pct'],'custo_comissao_extra_vs_3pct_mesmo_preco':r['preco']*(pct-comissao_atual)})
 assert r['preco']==r['custo_produto']+r['total_comissoes']+r['saldo_antes_impostos_fixos_encargos_adicionais']
 rows.append(r)
# Faixa 3% em 10% exatos, respeitando a leitura literal de "até 10%".
alternativas=[]
for extra,low,high in [(D('.10'),D('.03'),D('.04')),(D('.20'),D('.04'),D('.05'))]:
 preco=sistema_novo*(1+extra)
 alternativas.append({'acrescimo_pct':extra*100,'preco':preco,'faixa_inferior':resultado(preco,low),'faixa_superior':resultado(preco,high)})
# Demonstração do degrau: preço na faixa inferior versus um real acima.
th=sistema_novo*D('1.10')
antes=resultado(th,D('.03'));depois=resultado(th+D('1'),D('.04'))
degrau={'preco_antes':th,'preco_depois':th+D('1'),'comissao_antes':antes['comissao_vendedor'],'comissao_depois':depois['comissao_vendedor'],'variacao_saldo_empresa':depois['saldo_antes_impostos_fixos_encargos_adicionais']-antes['saldo_antes_impostos_fixos_encargos_adicionais']}
# Fórmula com tributação ad valorem constante t e custo nominal adicional constante F:
# saldo(P)=P*(1-vendedor-outros-t)-C-F; lucro líquido precisa de dados adicionais.
inputs={'fontes':{'reajuste_e_faixas':'Proposta direta de Victor no Telegram: sistema +15%; vendedor 3%,4%,5%,6% conforme sobrepreço.','custo_produto':'Diagnóstico inicial de 10 a 12/11/2026: custo do produto cerca de 49% da receita. Referência ilustrativa, não custo auditado deste projeto.','outras_comissoes':'contexto/empresa.md: gerente 2%, Victor 1,5%, supervisor de montagem 1%, técnico 1%.'},'base_hipotetica':base,'custo_pct_base_hipotese':custo_base_pct,'outras_comissoes_pct':outras,'outros_total_pct':outros_pct,'reajuste':reajuste,'premissas':['Comissão sobre valor integral da venda, não só sobre acréscimo.','Preço atualmente praticado igual ao sistema atual apenas para o exemplo.','Mesmo projeto e custo nominal de produto constante após reajuste; não aplicar 49% sobre receita futura.','Demais comissões mantidas sobre novo valor vendido.','Sem impostos, despesas fixas, encargos/reflexos adicionais de comissões, taxas financeiras, inflação de custos ou efeito de volume. Não é previsão de lucro líquido.','Cortes 10% e 20% sobrepostos no texto original. Cenários principais usam 15% e 25% para evitar a ambiguidade; alternativas calculam cada alíquota nos pontos de corte.','Nenhuma alteração em sistemas da empresa.']}
result={'premissas_e_fontes':inputs,'atual':atual,'sistema_novo':sistema_novo,'cenarios':rows,'alternativas_limites':alternativas,'degrau_exemplo':degrau}
def serial(obj):
 if isinstance(obj,D):return str(obj)
 raise TypeError(type(obj))
(P/'simulacao.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=serial))
headers=list(rows[0])
with (P/'simulacao.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=headers,delimiter=';');w.writeheader()
 for r in rows:w.writerow({k:str(v).replace('.',',') if isinstance(v,D) else v for k,v in r.items()})
print(json.dumps(result,ensure_ascii=False,indent=2,default=serial))
