#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <unistd.h>
#include <string.h>
#define thread_num 6

typedef struct
{
    int hist[25];
} Hist;


int id;
int main_thread;
int pid;
int numbers = 500 * 1000;
Hist *instance;

void printHistogram(int *hist) {
     int i, j;
     for (i = 0; i < 25; i++) {
          for (j = 0; j < hist[i]; j++) {
	       printf("*");
	   }
	   printf("\n");
     }
}

int main()
{
    srand(time(NULL));

    if ((id = shmget(IPC_PRIVATE, sizeof(Hist), IPC_CREAT | 0666)) < 0)
    {
        printf("womething went wrong while sharing memory");
        exit(-1);
    }

    main_thread = getpid();
    for (int i = 0; i < thread_num; i++)
    {
    	int gpid = getpid();
        if (gpid == main_thread){
            pid = fork();
            // printf("pid : %d\n",getpid());
            }
        else
            break;
    }
    if ((instance = (Hist *)shmat(id, NULL, 0)) == (Hist *)-1)
    {
        printf("something went wrong while connecting to shared memory");
        exit(-1);
    }
    
    if (getpid() == main_thread)
    {
        for (int i = 0; i < thread_num; i++)
        {
            wait(NULL);
        }
	//printf("2, %d\n",getpid());
    }
    else
    {
    	//printf("3, %d\n",getpid());
        int counter, randnum;
        for (int i = 0; i < numbers / thread_num; i++)
        {
            counter = 0;
            for (int j = 0; j < 12; j++)
            {
                randnum = rand() % 101;
                if (randnum >= 49)
                {
                    counter++;
                }
                else
                {
                    counter--;
                }
            }
            instance->hist[counter + 12]++;
        }

        exit(0);
    }

    printHistogram(instance->hist);

    return 0;
}





