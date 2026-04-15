int a = 5;
int b = 8;

int c = a + b;

bool myTest = c > 10;

if (myTest)
{
    Console.WriteLine($"The value of c is {c}, which is greater than 10.");
}
else
{
    Console.WriteLine($"The value of c is {c}, which is not greater than 10.");
}