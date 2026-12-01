def _formatted_rows(items, archived, default_owner):
    rows = []
    for item in items:
        if item['archived'] != archived:
            continue
        rows.append({
            'id': item['id'],
            'label': item['label'].strip(),
            'priority': item['priority'],
            'owner': item['owner'] if item['owner'] is not None else default_owner,
        })
    return sorted(rows, key=lambda row: -row['priority'])


def active_rows(items):
    return _formatted_rows(items, archived=False, default_owner='Unassigned')


def archived_rows(items):
    return _formatted_rows(items, archived=True, default_owner='Former member')
