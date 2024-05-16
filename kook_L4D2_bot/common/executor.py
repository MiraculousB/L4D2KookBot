import concurrent.futures

steam_exec = concurrent.futures.ThreadPoolExecutor(thread_name_prefix="steam", max_workers=4)
kook_exec = concurrent.futures.ThreadPoolExecutor(thread_name_prefix="kook", max_workers=4)
source_sever_exec = concurrent.futures.ThreadPoolExecutor(thread_name_prefix="source_sever", max_workers=4)