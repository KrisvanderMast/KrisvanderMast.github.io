---
layout: post
title: "Using VB.NET and C# in the same ASP.NET 2.0 project"
date: 2006-06-24T10:49:25.809625-07:00
tags: ["ASP.NET"]
author: "adminKris"
guid: "ac112d42-b984-4692-9d74-dd7166838737"
redirect_from:
  - /PermaLink,guid,ac112d42-b984-4692-9d74-dd7166838737.aspx/
  - /CommentView,guid,ac112d42-b984-4692-9d74-dd7166838737.aspx/
  - /UsingVBNETAndCInTheSameASPNET20Project.aspx/
  - /2006/06/24/UsingVBNETAndCInTheSameASPNET20Project.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-06-24T10:49:25.809625-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

You know that your collegue has created a class with interesting method that you like to reuse in your ASP.NET 2.0 web project but your project is in C#. Instead of waisting time to rewriting the whole chunk of code that your collegue wrote you can simply reuse the code. The only need is to create a couple of subfolders, putting your classes, C# and VB.NET, in these separate subfolders and put some extra configuration in the web.config file.

So for example you add these subfolders to the App\_Code folder: CSharp and VB.

In the web.config you put these lines in the <compilation> element:

```xml
  <system.web>
    <compilation debug="true">
      <codeSubDirectories>
        <add directoryName="CSharp"/>
        <add directoryName="VB"/>
      </codeSubDirectories>
    </compilation>


  </system.web>
```

Another nice thing about this is that you could also use it to organise your classes somewhat better. For example you can create several subdirectories which hold business classes that belong together and make them known in the <codeSubDirectories> element.

Grz, Kris.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (2)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://www.stream.com" rel="nofollow ugc noopener">Ahmad</a></strong> &middot; <time>July 13, 2006</time></p>
<p>Hi,<br>
This is indeed a wonderful way to use more than one language in our web application. However, according to the configuration you have shown, your VB folder would be able to access all classes in CSharp folder. However, vice-versa wont be possible. All the directories mentioned later would be able to access classes in the ones mentioned above them.<br>
<br>
I am facing major issue due to this. I have DataAccessLayer mentioned below BusinessLogiLayer folder. Hence BAL is able to access DAL classes, and not vice-versa.<br>
<br>
Help is most wanted. Thanks in advance.<br>
Ahmad</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>July 16, 2006</time></p>
<p>Hi,<br>
<br>
a 3-tier architecture works so that the DAL is only there to handle the database stuff while the BL can ask the DAL to peform some data access logic. The DAL isn't supposed to call methods from the BL layer.<br>
<br>
Grz, Kris.</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
