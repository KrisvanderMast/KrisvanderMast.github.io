---
layout: post
title: "Use parenthesis when using the null coalescing operator, operator precedence alert..."
date: 2006-08-18T05:30:17.265125-07:00
tags: [".NET 2.0"]
author: "adminKris"
guid: "34110744-e49c-40f1-a971-c92ffaadbec2"
redirect_from:
  - /PermaLink,guid,34110744-e49c-40f1-a971-c92ffaadbec2.aspx/
  - /CommentView,guid,34110744-e49c-40f1-a971-c92ffaadbec2.aspx/
  - /UseParenthesisWhenUsingTheNullCoalescingOperatorOperatorPrecedenceAlert.aspx/
  - /2006/08/18/UseParenthesisWhenUsingTheNullCoalescingOperatorOperatorPrecedenceAlert.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-08-18T05:41:24.343250-07:00
---

I've written already some articles in the past about the null coalescing operator (1) but recently my colleague found some "strange" behavior when using this operator. First of all the guilty code:

```csharp
using System;
using System.Collections.Generic;
using System.Text;

namespace ConsoleApplicationNullableTypes
{
   public class NullCoalescingTestWithinObject
   {
       static void Main(string[] args)
       {
           int multiplicator = 5;
           int workRegime = 6;

           SomeObject so = new SomeObject();
           so.Test = 7;

           decimal result = (so.Test ?? 0 * multiplicator) / workRegime;

           Console.WriteLine(result.ToString("N"));

           Console.ReadLine();
       }
   }

   internal class SomeObject
   {
       private decimal? _test;

       public decimal? Test
       {
           get { return _test; }
           set { _test = value; }
       }
   }
}
```

 The actual behavior for investigation is on line 17. The parenthesis are omitted around the statement *so.Test ?? 0*. This causes the following code to be produced (I used [Lutz Roeder's .NET Reflector](http://www.aisto.com/roeder/dotnet/) tool for this):

private static [void](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=1) **Main**([string](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=2)[] args) 
{ 
 [int](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=3) **num2** = 6; 
 [SomeObject](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=4) **obj1** = new [SomeObject](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=5)(); 
 obj1.[Test](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=6) = new [Nullable](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=7)<[decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=8)>(new [decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=9)(7)); 
 [Nullable](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=10)<[decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=11)> **nullable1** = obj1.[Test](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=12); 
 [Console](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=13).[WriteLine](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=14)(((nullable1.[HasValue](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=15) ? nullable1.[GetValueOrDefault](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=16)() : new [decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=17)(0)) / (([decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=18)) num2)).[ToString](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=19)("N")); 
 [Console](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=20).[ReadLine](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=21)(); 
}

The output is 1.17 and not really what one would expect.

Now with the parenthesis placed around the statement so.Test ?? 0 so line 17 becomes:

17 decimal result = ((so.Test ?? 0) \* multiplicator) / workRegime;

The output becomes 5.83 and is what is expected. Now the following code is generated:

private static [void](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=1) **Main**([string](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=2)[] args) 
{ 
 [int](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=3) **num1** = 5; 
 [int](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=4) **num2** = 6; 
 [SomeObject](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=5) **obj1** = new [SomeObject](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=6)(); 
 obj1.[Test](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=7) = new [Nullable](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=8)<[decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=9)>(new [decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=10)(7)); 
 [Nullable](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=11)<[decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=12)> **nullable1** = obj1.[Test](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=13); 
 [Console](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=14).[WriteLine](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=15)((((nullable1.[HasValue](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=16) ? nullable1.[GetValueOrDefault](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=17)() : new [decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=18)(0)) \* (([decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=19)) num1)) / (([decimal](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=20)) num2)).[ToString](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=21)("N")); 
 [Console](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=22).[ReadLine](http://www.aisto.com/roeder/dotnet/Default.aspx?Object=23)(); 
}

For developers whom are still new to this new operator you must be aware of the [operator precedence in C#](http://msdn2.microsoft.com/en-us/library/6a71f45d.aspx)(2). The \* operator is normally executed before the ?? operator. But in the generated code we can clearly see that the num1 variable, in our code multiplicator, is omitted which causes some strange side effects to your code to kick in.

Grz, Kris.

(1): [Testing upon Nullable types in C# 2.0](/2006/06/28/testing-upon-nullable-types-in-c-20.html) and [Be sure to put in some default value when testing with Nullable types in .NET 2.0](/2006/06/18/be-sure-to-put-in-some-default-value-when-testing-with-nullable-types-in-net-20.html). 
(2): [operator precedence in C#](http://msdn2.microsoft.com/en-us/library/6a71f45d.aspx)

[![kick it on DotNetKicks.com](http://www.dotnetkicks.com/Services/Images/KickItImageGenerator.ashx?url=http://blog.krisvandermast.com/UseParenthesisWhenUsingTheNullCoalescingOperatorOperatorPrecedenceAlert.aspx)](http://www.dotnetkicks.com/kick/?url=http://blog.krisvandermast.com/UseParenthesisWhenUsingTheNullCoalescingOperatorOperatorPrecedenceAlert.aspx)
