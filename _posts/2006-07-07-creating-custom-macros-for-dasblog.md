---
layout: post
title: "Creating custom macros for dasBlog"
date: 2006-07-07T11:42:12.400000-07:00
tags: ["Tutorial", "dasBlog", "Macros"]
author: "adminKris"
guid: "c004a971-c437-4234-8c9d-aeca21fdeddd"
redirect_from:
  - /PermaLink,guid,c004a971-c437-4234-8c9d-aeca21fdeddd.aspx/
  - /CommentView,guid,c004a971-c437-4234-8c9d-aeca21fdeddd.aspx/
  - /CreatingCustomMacrosForDasBlog.aspx/
  - /2006/07/07/CreatingCustomMacrosForDasBlog.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-10-23T07:58:03.497625-07:00
image:
  path: /images/posts/2006-07-07-creating-custom-macros-for-dasblog.png
  alt: "Creating custom macros for dasBlog"
---

dasBlog is a decent blogging engine originally created by Clemens Vasters. A nice thing that not many people seem to be aware of is that you can easily extend it by creating custom macros. Such a custom macro isn't anything else than just a class library that you can hook into your copy of dasBlog and use it later on in one of the available templates that make up the website.

I couldn't really find a lot of information about this, so I decided to create my own article about the subject that also puts in the solutions I found. 
Also I would like to show the code that I use in my current installment that's reusable directly for other dasBlog users.

Creation:

So, as I already mentioned, creating macros is just like creating a class library. So lets fire up vs.net, create a new project and in the templates choose Class library like in Figure 1. The name of the project is also important when we will be configuring dasBlog to let it know about the existence of our macros. I chose *MydasBlogMacros* but you can choose your own name of course.

[![](/images/dasBlogMacro_01_th.png)](/images/dasBlogMacro_01.png) 
**Figure 1**: Create a new project based upon the Class Library template.

If you haven't downloaded the code for dasBlog now's a good time to do so. You can download the bits from the official site(1) or you can use the guideline to get the latest bits and pieces(2) like I did.

Now we have to add 3 references in order to be able to create our custom macro. You do this by right clicking in the Solution Explorer of Visual Studio.NET on the References node. Take a look at Figure 2 to choose *System.Web*, and Figure 3 to choose 2 assemblies that are from dasBlog itself. These 2 are *newTelligence.DasBlog.Runtime* and *newTelligence.DasBlog.Web.Core*. The result is shown in Figure 4.

![](/images/dasBlogMacro_02_01.png) 
**Figure 2**: locate and choose System.Web

![](/images/dasBlogMacro_02_02.png) 
**Figure 3**: Navigate to the bin folder of the compiled bits of dasBlog and select the needed assemblies.

![](/images/dasBlogMacro_solexpl.png) 
**Figure 4**: After adding the needed references.

In Figure 4 you can also see that I deleted the default Class1.cs file and added a new class with the name *Macros.cs*. This is the only class we'll need for the moment. Here's the code for the Macros class:

```csharp
using System;
using System.Collections.Generic;
using System.Text;
using System.Web.UI;
using newtelligence.DasBlog.Runtime;
using newtelligence.DasBlog.Web.Core;

namespace MydasBlogMacros
{
   public class MyMacros
   {
       protected SharedBasePage sharedBasePage;
       protected Entry currentEntry;

       public MyMacros(SharedBasePage page, Entry entry)
       {
           sharedBasePage = page;
           currentEntry = entry;
       }

       public virtual Control EmailIt(string linkText, string cssStyle)
       {
           if (this.currentEntry != null)
           {
               string link = this.currentEntry.Link != null
                   ? this.currentEntry.Link : Utils.GetPermaLinkUrl(this.currentEntry);

               return new LiteralControl("<a href=\"mailto:?subject=" + this.currentEntry.Title +
                   "&body=I found this to be a great read: " + link +
                   ". Hope you like it too.\" class=\"" +
                   cssStyle + "\">" + linkText + "</a>");
           }

           return new LiteralControl("");
       }

       public virtual Control Delicious(string linkText, string cssStyle)
       {
           if (this.currentEntry != null)
           {
               string link = this.currentEntry.Link != null
                   ? this.currentEntry.Link : Utils.GetPermaLinkUrl(this.currentEntry);

               return new LiteralControl("<a href=\"http://del.icio.us/post?url=" + link
                   +  "&title=" + this.currentEntry.Title + "\" class=\"" + cssStyle + "\">"
                   + linkText + "</a>");
           }

           return new LiteralControl("");
       }

       public virtual Control Digg(string linkText, string cssStyle)
       {
           string link = this.currentEntry.Link != null
                   ? this.currentEntry.Link : Utils.GetPermaLinkUrl(this.currentEntry);

           return new LiteralControl("<a href=\"http://www.digg.com/submit?url=" + link +
               "\" class=\"" + cssStyle + "\">"
               + linkText + "</a>");
       }

       public virtual Control Technorati(string linkText, string cssStyle)
       {
           if (this.currentEntry != null)
           {
               string link = this.currentEntry.Link != null
                   ? this.currentEntry.Link : Utils.GetPermaLinkUrl(this.currentEntry);

               return new LiteralControl("<a href=\"http://www.technorati.com/search/" +
                   this.currentEntry.Title +
                   "\" class=\"" + cssStyle + "\">"
                   + linkText + "</a>");
           }

           return new LiteralControl("");
       }
   }
}
```

Note that the signature in the constructor is required in order to let the macros work! 
Besides the constructor I created 4 methods, which will be the macros eventually, the first one EmailIt is for creating a link with the url of the current item in the body so someone can easily mail it to someone whom (s)he thinks will also be interested in the article. The other 3 are for well known web 2.0 services: del.icio.us, digg and technorati.

The methods/macros take all 2 input parameters: the string to appear in the link and the css style that will go in the class attribute of the rendered tag. Separating content and layout has several benefits: it's easy to update in a single place and an external .css file can be cached on the client.

After compiling the source code, preferably in Release mode, and after that open windows explorer and navigate to where the .dll file is created. By default this will be the place where you created your project and in there the subfolders /bin/Release. Now copy the .dll file to the /bin subfolder of the dasBlog solution (this is the same folder where you got your references from).

Configure dasBlog:

We created our macros assembly, dropped it in the /bin folder of the dasBlog folder, but we still need to configure dasBlog in such a way that it knows of the existance of our macros. This is entirely done in the web.config file that can be found in the root folder of dasBlog. Open it with your favorite IDE and uncomment the following line at the top of the web.config:

```
<section name="newtelligence.DasBlog.Macros" type="newtelligence.DasBlog.Web.Core.MacroSectionHandler, newtelligence.DasBlog.Web.Core" />
```

Now navigate to the tag <newtelligence.DasBlog.Macros>, uncomment it and add this line:

<add macro="mymacros" type="MydasBlogMacros.MyMacros, MydasBlogMacros"/>

Remember I told in the previous part that you could name your solution somewhat else, well here that name comes into play. If you take a look at the previous line you can see this combination: type="TypeName, Name of the assembly". TypeName in this case is NameSpace.ClassName. The name in the macro attribute, in this example mymacros will be used when we want to use a specific macro.

Use the macro in your template:

So at this point we created our macros, configured dasBlog that they exist. Now comes the part where we embed, or better use, our macros so they become visible in the what a visitor can see by altering the templates in the themes. dasBlog ships with several themes out of the box and people can switch between them. You can however push visitors to only have one theme available by deleting the rest of the themes. If you don't this you'll need to do the next steps for every theme if you want those themes to also have your macros available.

Navigate to the theme folder of choice. There you'll see several .css files and 3 files that have the extension .blogtemplate. Because the macros will be used for every item, they contain specific information for a specific item, open the itemTemplate.blogtemplate file. Here you can call a macro with the following syntax:

**<%EmailIt("Email it!", "mailLinkStyle")|mymacros%>**.

The call can be easily identified, it's the first macro in our example EmailIt. The method takes 2 parameters. After the method call you see the | followed by the name we provided in the macro attribute when we configured the web.config. I also created a new external .css file where I put the specific styles. After that I imported the newly created file into the base.css file with this statement: @import url("mymacros.css");

Resources:

- (1): [dasBlog download](https://sourceforge.net/project/showfiles.php?group_id=127624). 
- (2): [Compiling the dasBlog source code](https://web.archive.org/web/20121125090505/http://robosapient.com:80/2006/06/07/RePost+Of+Compiling+The+DasBlog+Source+Code+From+DasBloginfo.aspx) *(archived)*. 
- The class FooMacros in the dasBlog total solution. 
- [Creating dasBlog macros](https://web.archive.org/web/20080117113325/http://www.vasanth.in:80/2006/02/01/CreatingMacrosForDasBlog.aspx) *(archived)*.

Well that's it for this article. I hope you found it interesting and if you create new macros yourself or have questions feel free to use the Comments field to let me know.

Grz, Kris.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (8)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://www.dotnetkicks.com/" rel="nofollow ugc noopener">Gavin</a></strong> &middot; <time>July 09, 2006</time></p>
<p>Nice artice.<br>
<br>
Where is the 'kick it' link? ;)</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>July 09, 2006</time></p>
<p>I was copy pasting it in the article when you commented on it. Great that you liked the article. I put some time in it and hope everything is clear to the readers.<br>
<br>
Grz, Kris.</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.dnup.dk" rel="nofollow ugc noopener">Peter</a></strong> &middot; <time>July 20, 2006</time></p>
<p>well - I have always used VB - do you have any idea how to write the templatecode in VB - caus I dont understand C# :)<br>
<br>
Aaaaaand - how did you get the vertification bellow? (- the comments-vertification to prevent spamming...)</p>
</blockquote>

<blockquote>
<p><strong><a href="http://russianbattle.5gigs.com/cellulite-out-of-the-skin.html" rel="nofollow ugc noopener">Cellulite</a></strong> &middot; <time>July 20, 2006</time></p>
<p>Its realy helpfull article! Thanks for author!</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>July 23, 2006</time></p>
<p>Hi Peter,<br>
<br>
You can always start a C# class library project, copy paste the code and build it in release mode which will give you assembly needed which you can put in the /bin folder of dasBlog in order to work. If you want to translate it you can use this conversion tool: http://www.developerfusion.co.uk/utilities/convertcsharptovb.aspx.<br>
<br>
To get the verification tool to work you log in as an administrator on your dasBlog and go the Configuration page. The last checkbox, for CAPTCHA, needs to be checked in order to get it.<br>
<br>
Grz, Kris.</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.dnup.dk" rel="nofollow ugc noopener">Peter</a></strong> &middot; <time>August 01, 2006</time></p>
<p>Okay... i know its not your problem or anything but it seems like you someting about this compared to other :)<br>
<br>
Well - i have now - for three days in a row tried to do the VB-thing but still without any result.<br>
I have created a project in VS2003 that holds the HelloWorld (Vasanth link) in both languages: VB.NET and C#. The C#-compiled dll-works fine but the same code translated without any builderror in VB dosnt work.<br>
<br>
I then tried to build a new project in VS2005 - same thing: a C#-version and a VB-version. None of these compilations works at all...<br>
I am about to grab my hair, pull it out, glue it back on and then pull it off just to make a robe so i can hang myself in it...<br>
<br>
Do you have any, just any, idea what i am doing wrong?<br>
<br>
<br>
// peter</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>August 02, 2006</time></p>
<p>Hi,<br>
<br>
I hope you still have some hair left. For the assembly created with vs.net 2005 you need to set that the dasBlog application runs under ASP.NET 2.0. I have only tested this scenario and I also know that a friend of mine did succesfully implement it as well. After my new custom macros are ready I tend to place them available for download. I hope to complete them in about 2 weeks.<br>
<br>
Grz, Kris.</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.dnup.dk" rel="nofollow ugc noopener">Peter</a></strong> &middot; <time>August 02, 2006</time></p>
<p>wonderful :)<br>
<br>
Well i saw your guide was a VS2005 and i started to tick my eyes while thinking how-do-he-do-that(?)... Anyway i am exited about the code in the assembly-file that you mentioned... i almost know like nothing about that file execept that it does exists.<br>
<br>
But again: if you know somebody that succesfully implemented a VB-module/macro in dasBlog - i would be a biiiit glad if you would forward a solution or print it on your blog...<br>
<br>
<br>
// peter</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
