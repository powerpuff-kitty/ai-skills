from row_formatters import active_rows, archived_rows


DISPLAY_HEADING = 'Queue'


def queue_view(items):
    rows = active_rows(items)
    return {'heading': DISPLAY_HEADING, 'count': len(rows), 'preview': rows[:2]}


def archive_view(items):
    rows = archived_rows(items)
    return {'count': len(rows), 'preview': rows[:2]}
