from datetime import datetime


def safe_date(text, fmt):
    try:
        return datetime.strptime(text, fmt)
    except ValueError:
        return None

def safe_float(text):
    try:
        return float(text)
    except ValueError:
        return None

def best_key(values): # pattern : BEST SO FAR
    # in: any key:number dict, out: the key with the biggest number
    best = None
    best_value = 0
    for name, value in values.items():
        if value > best_value:
            best_value = value 
            best = name
    return best

def worst_key(values):
    # IN : any key : number dict, out : the key with smallest number
    worst = None
    worst_value = 0
    for item, value in values.items():
        if worst is None  or value < worst_value:
            worst_value = value
            worst = item
    return worst

def safe_int(text):
    # in: text → out: whole number, or None if not a whole number
    try:
        return int(text)
    except ValueError:
        return None