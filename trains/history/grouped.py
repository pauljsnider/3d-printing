from pathlib import Path
src=Path('opposite.py').read_text()
src=src[:src.index(' parts.extend')] + '''
 group=t.util.concatenate([w,m.copy().apply_translation([0,22,0])])
 parts.append((name+' car and name',177,28+160*i,[(group,col)]))
parts.insert(0,('V2 couplers',15,80,[(t.util.concatenate([k.copy().apply_translation([0,32*i,0]) for i in range(4)]),3)]))
''' + src[src.index('z=zipfile'):]
src=src.replace('Opposite-Train','Express').replace("cfg.update(","cfg.update(print_sequence='by object',enable_prime_tower='0',").replace("layer_height='0.24'","layer_height='0.2'").replace("wall_loops='2'","wall_loops='3'").replace('10%','15%')
exec(src)
