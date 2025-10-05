# Naive, in-memory progress storage
progress_store = {}

def set_progress(job_id, percent):
    progress_store[job_id] = int(percent)
