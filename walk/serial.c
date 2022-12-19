#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>

int numbers = 500 * 1000;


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

	int randnum;
	int counter = 0;
	int hist[25] = {0};

	for (int i = 0; i < numbers; i++)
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
		hist[counter + 12]++;
	}

	printHistogram(hist);

	return 0;
}


