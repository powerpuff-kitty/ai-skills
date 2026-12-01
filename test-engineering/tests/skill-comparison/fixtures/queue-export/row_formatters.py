def active_rows(items):
    rows = []
    for item in items:
        if item['archived']:
            continue
        rows.append({
            'id': item['id'],
            'label': item['label'].strip(),
            'priority': item['priority'],
            'owner': item['owner'] if item['owner'] is not None else 'Unassigned',
        })
    return sorted(rows, key=lambda row: -row['priority'])


def archived_rows(items):
    rows = []
    for item in items:
        if not item['archived']:
            continue
        rows.append({
            'id': item['id'],
            'label': item['label'].strip(),
            'priority': item['priority'],
            'owner': item['owner'] if item['owner'] is not None else 'Former member',
        })
    return sorted(rows, key=lambda row: -row['priority'])
