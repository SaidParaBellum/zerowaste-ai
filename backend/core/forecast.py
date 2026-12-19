from statistics import mean
from functools import lru_cache

METHODS=('Recent mean','Seasonal naive','Random forest')

def predict(history, days, method):
    h=list(history); out=[]
    if not h: return [0.0]*days
    if len(h)<8: method="Recent mean"
    if method=='Random forest':
        from sklearn.ensemble import RandomForestRegressor
        X=[[i%7,mean(h[i-7:i]),h[i-7]] for i in range(7,len(h))]
        model=RandomForestRegressor(n_estimators=40,min_samples_leaf=2,random_state=42,n_jobs=1).fit(X,h[7:])
    for _ in range(days):
        if method=='Recent mean': p=mean(history[-7:])
        elif method=='Seasonal naive': p=h[-7]
        else: p=float(model.predict([[len(h)%7,mean(h[-7:]),h[-7]]])[0])
        p=max(0,p); h.append(p); out.append(p)
    return out

@lru_cache(maxsize=512)
def select(history):
    if len(history)<28: return 'Recent mean',None
    # Expanding-window validation; final seven days never select the model.
    train=history[:-7]; scores={}; residuals={}
    origins=list(range(len(train)-7,13,-7))[:8][::-1]
    for method in METHODS:
        errors=[]
        for end in origins:
            actual=train[end:end+7]; pred=predict(train[:end],7,method)
            errors.extend(abs(a-b) for a,b in zip(actual,pred))
        residuals[method]=errors
        scores[method]=mean(errors)
    best=min(METHODS,key=lambda m:scores[m])
    test=history[-7:]; errors={m:sum(abs(a-b) for a,b in zip(test,predict(train,7,m))) for m in METHODS}
    results={m:round(v/7,2) for m,v in errors.items()}
    wape={m:round(100*v/sum(test),2) if sum(test)>0 else None for m,v in errors.items()}
    return best,{'mae':results[best],'baseline_mae':results[METHODS[0]],'test_days':7,'models':results,'wape':wape,'validation_mae':{m:round(v,2) for m,v in scores.items()},'folds':len(origins),'selection':'Lowest rolling validation MAE; final 7 days held out','error_radius':round(sorted(residuals[best])[int(.9*(len(residuals[best])-1))],2)}

@lru_cache(maxsize=512)
def cached(history,days):
    method,validation=select(history)
    return predict(history,days,method),method,validation

def analyze(p,uplift=.25):
    daily,method,validation=cached(tuple(p['history']),max(7,p['days'])); demand=sum(daily[:p['days']]); stock=p['stock']; sales=min(stock,demand); waste=stock-sales
    improved=max(0,stock-demand*(1+uplift)); saved=waste-improved
    scenarios=[]
    for discount in (0,.1,.2,.3,.4,.5):
        sold=min(stock,demand*(1+2*discount)); scenarios.append({'discount':round(discount*100),'sold':round(sold,2),'waste':round(stock-sold,2),'recovery':round(sold*p['cost']*(1-discount),2)})
    best=max(scenarios,key=lambda s:(s['recovery'],-s['waste']))
    return {**p,'demand':round(demand,2),'sales':round(sales,2),'daily':[round(x,2) for x in daily[:p['days']]],'week':[round(x,2) for x in daily[:7]],'waste':round(waste,2),'risk':round(100*waste/max(stock,1),1),'waste_kg':round(waste*p['weight'],2),'saved_kg':round(saved*p['weight'],2),'saved_cost':round(saved*p['cost'],2),'scenarios':scenarios,'best':best,'validation':validation,'method':method,'action':('Expired: isolate and follow disposal rules' if p['days']==0 else 'Consider discount or safe donation before expiry') if waste>0 else 'Maintain current stock plan'}
