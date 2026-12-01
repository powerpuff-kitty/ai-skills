def _rows_for_state(items, *, archived, missing_owner):
    rows = []
    for item in items:
        if bool(item['archived']) != archived:
            continue
        rows.append({
            'id': item['id'],
            'label': item['label'].strip(),
            'priority': item['priority'],
            'owner': item['owner'] if item['owner'] is not None else missing_owner,
        })
    return sorted(rows, key=lambda row: -row['priority'])


def active_rows(items):
    return _rows_for_state(items, archived=False, missing_owner='Unassigned')


def archived_rows(items):
    return _rows_for_state(items, archived=True, missing_owner='Former member')
