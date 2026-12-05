a=json.loads((E/'t13.json').read_text());b=json.loads((ROOT/'inputs/measure/2026-12-05-0.4.0-0bc8388/t13_compare_sharpness.json').read_text());av=a.pop('versions');bv=b.pop('versions');same=a==b
stats={}
st=[v['stationary']['end_to_end'] for v in a['signals'].values() if 'stationary' in v];tv=[v['time_varying'] for v in a['signals'].values() if 'time_varying' in v]
stats['stationary']={'signals':len(st),'max_abs':max(x['max_abs_diff'] for x in st),'max_rel':max(x['max_rel_diff'] for x in st)}
for mode in ['mosqito_tail','zero']:
 for span in ['trimmed','whole']:
  rows=[v[mode][span] for v in tv];stats[mode+'_'+span]={'signals':len(rows),'max_abs':max(x['max_abs_diff'] for x in rows),'max_rel':max(x['max_rel_diff'] for x in rows),'violations':sum(x['violations'] for x in rows)}
result={'identical_except_versions':same,'actual_versions':av,'provided_versions':bv,'formula_max_rel':a['formula_max_rel'],'verdict':a['verdict'],'rules':a['rules'],'derived_maxima':stats}
(E/'t13-comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2));assert same
