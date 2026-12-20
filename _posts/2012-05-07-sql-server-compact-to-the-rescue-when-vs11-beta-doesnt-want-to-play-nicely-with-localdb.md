---
layout: post
title: "SQL Server Compact to the rescue when VS11 Beta doesn’t want to play nicely with LocalDB"
date: 2012-05-07T15:12:44.444642-04:00
tags: ["SQL Server", "SQL Server Compact", "Entity Framework", "Nuget"]
author: "adminKris"
guid: "0455bebe-c160-4493-b109-5b757e40582c"
redirect_from:
  - /PermaLink,guid,0455bebe-c160-4493-b109-5b757e40582c.aspx/
  - /CommentView,guid,0455bebe-c160-4493-b109-5b757e40582c.aspx/
  - /SQLServerCompactToTheRescueWhenVS11BetaDoesntWantToPlayNicelyWithLocalDB.aspx/
  - /2012/05/07/SQLServerCompactToTheRescueWhenVS11BetaDoesntWantToPlayNicelyWithLocalDB.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2012-05-07T15:12:44.444642-04:00
image:
  path: /images/posts/2012-05-07-sql-server-compact-to-the-rescue-when-vs11-beta-doesnt-want-to-play-nicely-with-localdb.png
  alt: "SQL Server Compact to the rescue when VS11 Beta doesn’t want to play nicely with LocalDB"
---

Today I was trying to run a sample application for VS11 Beta that I found online: [Download Hands-on Lab Source Files](http://az12722.vo.msecnd.net/vs11trainingcourse1-2/labs/aspnetwebforms451-2-0/Source.zip "Download Hands-on Lab Source Files"). However when trying to run the pages I encountered the following error:

[![A network-related or instance-specific error occurred while establishing a connection to SQL Server. The server was not found or was not accessible. Verify that the instance name is correct and that SQL Server is configured to allow remote connections. (provider: SQL Network Interfaces, error: 26 - Error Locating Server/Instance Specified)](/images/ProviderIncompatibleException_thumb.png "ProviderIncompatibleException")](/images/ProviderIncompatibleException_2.png)

Looking into the inner exception:

[![ANetworkRelatedErrorOccured](/images/ANetworkRelatedErrorOccured_thumb_1.png "ANetworkRelatedErrorOccured")](/images/ANetworkRelatedErrorOccured_4.png)

gave me the following:

**A network-related or instance-specific error occurred while establishing a connection to SQL Server. The server was not found or was not accessible. Verify that the instance name is correct and that SQL Server is configured to allow remote connections. (provider: SQL Network Interfaces, error: 26 - Error Locating Server/Instance Specified)**.

Ouch!

Well, what I could’ve done is trying to fiddle around with settings of SQL Server, trying to get it right and working. However I noticed that [Entity Framework](http://msdn.microsoft.com/en-us/library/bb399567.aspx "Entity Framework") was being used and in the code I found this little piece:

```csharp
public class ProductsContext : DbContext
{
    public ProductsContext() : base("WebFormsLab-Products")
    {
    }

    public DbSet<Category> Categories { get; set; }

    public DbSet<Product> Products { get; set; }

    public DbSet<Customer> Customers { get; set; }
}
```

Inherits from DbContext? Aha, that’s interesting. Now, let me see if we can get SQL Server Compact into play. Well, we can. There’s a nice [Nuget package](http://www.nuget.org/ "Nuget") available:

`PM> Install-Package EntityFramework.SqlServerCompact`

This will update the web.config as well as besides downloading the package. Now running the same page again it shows the information nicely instead of giving that nasty error. Also it generated a new database file in the App\_Data subfolder:

[![sdfcreated](/images/sdfcreated_thumb.png "sdfcreated")](/images/sdfcreated_2.png)

Super!

Conclusion: SQL Server Compact to the rescue together with Entity Framework Code First. It’s easy to integrate via Nuget and it simply works (disclaimer: on this machine).

Grz, Kris.
