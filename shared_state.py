import queue

notification_queue = queue.Queue() #Scheduler/dashboard -> GUI, in-app banner text
link_result_queue = queue.Queue() #LinkServer -> GUI, fire when bank connects
monthly_report_queue = queue.Queue() #Scheduler -> GUI, triggers monthly popup