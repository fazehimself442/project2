import urllib.request
import sys
urls=[
"https://images.unsplash.com/photo-1511919884226-fd3cad34687c?auto=format&fit=crop&w=1200&q=80",
"https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1200&q=80",
"https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
]
paths=["static/commute/bus1.jpg","static/commute/bus2.jpg","static/commute/bus3.jpg"]
for u,p in zip(urls,paths):
    print('Downloading',u,'→',p)
    try:
        urllib.request.urlretrieve(u,p)
    except Exception as e:
        print('ERROR',e)
        sys.exit(1)
print('Done')
