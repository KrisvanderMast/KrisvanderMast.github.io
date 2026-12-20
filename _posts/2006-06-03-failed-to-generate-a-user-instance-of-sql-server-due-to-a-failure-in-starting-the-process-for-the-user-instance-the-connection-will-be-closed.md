---
layout: post
title: "Failed to generate a user instance of SQL Server due to a failure in starting the process for the user instance. The connection will be closed."
date: 2006-06-03T11:23:25.211000-07:00
tags: ["ASP.NET", "SQL Server"]
author: "adminKris"
guid: "f92c2275-8e10-4b00-9f9b-83552d87a450"
redirect_from:
  - /PermaLink,guid,f92c2275-8e10-4b00-9f9b-83552d87a450.aspx/
  - /CommentView,guid,f92c2275-8e10-4b00-9f9b-83552d87a450.aspx/
  - /FailedToGenerateAUserInstanceOfSQLServerDueToAFailureInStartingTheProcessForTheUserInstanceTheConnectionWillBeClosed.aspx/
  - /2006/06/03/FailedToGenerateAUserInstanceOfSQLServerDueToAFailureInStartingTheProcessForTheUserInstanceTheConnectionWillBeClosed.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-06-09T10:20:40.527616-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

Like most ASP.NET developers I also first installed SQL Express 2005 together with visual studio.net 2005. After a while however I decided to get it off my dev laptop and install the full blown SQL Server 2005 instead because I wanted to test against this database and because I also needed it for an internal course at work. Things went fine, I also played around with the [aspnet\_regsql tool](http://msdn2.microsoft.com/en-us/library/ms229862.aspx) to make a dedicated database for my ASP.NET 2.0 services like Membership. I even changed the default setting for the LocalSqlServer connection string in my machine.config file in order to not be forced to override that setting in each new webproject I created.

After a while I felt the urge to reïnstall SQL Express 2005 because I downloaded several example sites and starter kits. Although it's quite easy to attach a .mdf file to SQL Server 2005, you can read my blogpost about it here: [Attaching a .mdf file when you don't have the .ldf file available](/2006/05/29/attaching-a-mdf-file-when-you-dont-have-the-ldf-file-available.html).

The installation went smoothly, I could see the extra database in SQL Server Management Studio but when I wanted to add a new local database, ie SQL Express database, in the App\_Data subfolder of a web project I got this error:

"*Failed to generate a user instance of SQL Server due to a failure in starting the process for the user instance. The connection will be closed.*"

Huh?

Well I search around, gained some knowledge about the problem and thought I share it with you:

First you'll need to open up SQL Server Configuration Manager. Navigate to that in the menu like **Microsoft SQL Server 2005 > Configuration tools > SQL Server Configuration Manager**. Take a look at figure 1:

[![](/images/SQLServerConfigurationManag.png)](/images/SQLServerConfigurationManag_original.png) 
**Figure 1**: The SQL Server Configuration Manager tool.

Double click, or right click and choose Properties, of the selected line and you'll get the properties window which you can see in Figure 2:

![](/images/SQLServerConfigProperties.gif) 
**Figure 2**: The properties window

You'll need to make sure that the **Local system** is selected.

The second part of the solution's to delete the following folder on your hard drive: ***c:\Documents and Settings\[user]\Local Settings\Application Data\Microsoft\Microsoft SQL Server Data\SQLEXPRESS***(1). This folder's used to store information and apparently it messes up the proper working of SQL Express.

Grz, Kris.

(1): <http://forums.microsoft.com/msdn/showpost.aspx?postid=98346&siteid=1>

<!-- dasblog-comments:start -->

---

## Comments from the old blog (2)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong>Joaquin</strong> &middot; <time>August 02, 2006</time></p>
<p>Excellent article, I was searching on the web and your solution for the problem is the best!.<br>
Thanks for the help.<br>
<br>
Best Regards.</p>
</blockquote>

<blockquote>
<p><strong>Ronnel</strong> &middot; <time>August 23, 2006</time></p>
<p>Thanks Cris for this! :)</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
