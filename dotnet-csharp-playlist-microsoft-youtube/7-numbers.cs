// // int a = 18;
// // int b = 6;
// int a = 2100000000;
// int b = 2100000000;
// // long c = (long)a + (long)b;
// long c = checked(a+b);
// Console.WriteLine  (c);

// double a = 42.1;
// float b = 42.3f;
// double c = a + b;
// Console.WriteLine(c);

decimal a = 42.1M; // explicitly specify decimal type
decimal b = 42.3M;

decimal c = a + b;
Console.WriteLine($"the sum of {a} and {b} is {c}.");