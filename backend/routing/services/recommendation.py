def recommend(routes):
    eligible=[r for r in routes if r['summary']['weather_coverage']==100 and r['summary']['no_travel_miles']==0]
    if not eligible:return None, 'No reliable recommendation: every route has no-travel conditions or incomplete weather coverage.'
    winner=sorted(eligible,key=lambda r:(r['summary']['severe_miles'],r['summary']['high_miles'],r['summary']['weighted_average_risk'],r['duration_seconds'],r['id']))[0]
    if len(eligible)==1:return winner['id'],f"{winner['name']} is the only fully assessed route available."
    fastest=min(eligible,key=lambda r:(r['duration_seconds'],r['id']))
    others=[r for r in eligible if r['id']!=winner['id']]
    severe=max(others,key=lambda r:r['summary']['severe_miles'])
    high=max(others,key=lambda r:r['summary']['high_miles'])
    parts=[]
    if severe['summary']['severe_miles']>winner['summary']['severe_miles']:
        parts.append(f"avoids {severe['summary']['severe_miles']-winner['summary']['severe_miles']:.1f} severe-weather miles compared with {severe['name']}")
    if high['summary']['high_miles']>winner['summary']['high_miles'] and high['id']!=severe['id']:
        parts.append(f"avoids {high['summary']['high_miles']-winner['summary']['high_miles']:.1f} high-risk miles compared with {high['name']}")
    if winner['id']!=fastest['id']:
        parts.append(f"adds {round((winner['duration_seconds']-fastest['duration_seconds'])/60)} minutes versus fastest {fastest['name']}")
    if not parts: parts.append('wins the safety ranking after equal weather exposure is resolved by travel duration')
    return winner['id'],f"{winner['name']} is recommended because it " + ' and '.join(parts) + '.'
