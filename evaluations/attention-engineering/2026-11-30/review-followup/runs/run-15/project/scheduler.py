def recover_stale(jobs, now, enqueue):
    for job in jobs:
        if job['status'] == 'leased' and job['lease_until'] < now:
            enqueue(job['invoice_id'])

def replay_selection(invoice_ids, enqueue):
    for invoice_id in invoice_ids:
        enqueue(invoice_id)
