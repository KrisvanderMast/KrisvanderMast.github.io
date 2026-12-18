---
layout: post
title: "Testing upon Nullable types in C# 2.0"
date: 2006-06-28T12:59:22.437000-07:00
tags: [".NET 2.0"]
author: "adminKris"
guid: "cd198e55-67a4-4e60-b8a9-91f72915197c"
redirect_from:
  - /PermaLink,guid,cd198e55-67a4-4e60-b8a9-91f72915197c.aspx/
  - /CommentView,guid,cd198e55-67a4-4e60-b8a9-91f72915197c.aspx/
  - /TestingUponNullableTypesInC20.aspx/
  - /2006/06/28/TestingUponNullableTypesInC20.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-07-12T13:20:02.062500-07:00
---

Most people that use C# are quite familiar with the if() expression and the (?:) conditional/ternary operator. In C# 2.0, the Visual C# team introduced another operator that's less known: the ?? or null coalescing operator. A quick demo explains how to use it. The result can be seen in Figure 1:

```csharp
using System;
using System.Collections.Generic;
using System.Text;

namespace ConsoleApplicationNullableTypes
{
   class Program
   {
       static void Main(string[] args)
       {
           int? input = null;

           IfStatements(input);

           // Now fill up the nullable input with some value.
           input = 99999;

           IfStatements(input);

           Console.ReadLine();
       }

       /// <summary>
       /// Show the 3 different ways to write the same if functionality in C# 2.0.
       /// </summary>
       /// <param name="input"></param>
       private static void IfStatements(int? input)
       {
           int result;
           // Scenario 1, normal if statement
           if (input.HasValue)
               result = input.Value;
           else
               result = 200;

           Console.WriteLine("Scenario 1, result: " + result.ToString());

           // Scenario 2, using the conditional/ternary operator
           result = input.HasValue ? input.Value : 200;

           Console.WriteLine("Scenario 2, result: " + result.ToString());

           // Scenario 3, using the null coalescing operator new to C# 2.0.
           result = input ?? 200;

           Console.WriteLine("Scenario 3, result: " + result.ToString());
           Console.WriteLine();
       }
   }
}
```

The 3 different manners of writing the same test. Scenario 1, line number 31, is the normal if statement. Scenario 2 uses the conditional/ternary operator and just like in scenario 1 the new method HasValue is used to check if the nullable type has a value. If so then one could fetch the value by using the Value property on the nullable type. 
Scenario 3, line number 44, uses the new null coalescing operator which is [only available in C# 2.0](http://msdn2.microsoft.com/en-us/library/2hxce09y.aspx).

Since I started developing with C# 2.0 in May 2005 I used to use the code like described in scenario 2 until I found out about the null coalescing operator. I find it easier to read and to use in my code. But because I found out that not too many people seem to be aware of this new gem in the C# 2.0 language I wanted to show it off in an article.

![](/images/nullcoalescing_conditional_.png) 
**Figure 1**: The result of the test.

I also blogged about using testing serious with nullable types in the past: [Be sure to put in some default value when testing with Nullable types in .NET 2.0](/2006/06/18/be-sure-to-put-in-some-default-value-when-testing-with-nullable-types-in-net-20.html).

Grz, Kris.

[![kick it on DotNetKicks.com](http://www.dotnetkicks.com/Services/Images/KickItImageGenerator.ashx?url=http://blog.krisvandermast.com/TestingUponNullableTypesInC20.aspx)](http://www.dotnetkicks.com/kick/?url=http://blog.krisvandermast.com/TestingUponNullableTypesInC20.aspx)
