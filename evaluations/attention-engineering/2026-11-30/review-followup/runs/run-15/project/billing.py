def issue(invoice_id, ledger):
    entry = {'invoice_id': invoice_id, 'entry_id': len(ledger) + 1}
    ledger.append(entry)
    return entry
