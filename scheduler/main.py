class Job:
    def __init__(self, pid, bt, prio) -> None:
        self.pid = pid
        self.bt = bt
        self.prio = prio
        self.wt = None
        self.tt = None


def calc(jobs):
    t = 0
    for j in jobs:
        j.wt = t
        t += j.bt
        j.tt = t


def job_print(jobs):
    wsum = 0
    tsum = 0
    for j in jobs:
        print(f"{j.pid = } , {j.bt = } , {j.prio = } , {j.wt = } , {j.tt = }")
        print('--'*4)
        wsum += j.wt
        tsum += j.tt

    print('avg wait ', wsum/len(jobs))
    print('avg total ', tsum/len(jobs))


mode = int(input("1.FCFS\n2.Shortest\n3.priority\n4.roundrobin\n:"))


jobs = [

    Job(0, 7, 1),
    Job(1, 3, 4),
    Job(2, 9, 2),
    Job(3, 1, 3),

]


if mode == 1:
    calc(jobs)
    job_print(jobs)
elif mode == 2:
    jobs.sort(key=lambda x: x.bt)
    calc(jobs)
    job_print(jobs)
elif mode == 3:
    jobs.sort(key=lambda x: x.prio)
    calc(jobs)
    job_print(jobs)
elif mode == 4:
    quantom = 2
    t = 0
    i = 0
    lj = len(jobs)
    while True:
        if i == len(jobs):
            break



        j = jobs[i]


        if j.bt < quantom:
            j.wt = t
            t += quantom
            j.tt = t
            print("pid (end) = " , j.pid , f"@ {t}")  
            
        else:
            j.bt -= quantom
            t+=quantom
            jobs.append(j)
            print("pid (undone) = " , j.pid , f"@ {t}")  
            
        

        i+=1

    wsum = 0
    tsum = 0
    for i in range(lj):
        j = jobs[i]
        wsum += j.wt
        tsum += j.tt

    print('avg wait ', wsum/len(jobs))
    print('avg total ', tsum/len(jobs))