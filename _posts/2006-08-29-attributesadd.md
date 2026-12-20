---
layout: post
title: "Attributes.Add()"
date: 2006-08-29T11:21:02.936000-07:00
tags: ["ASP.NET", "Tutorial", "JavaScript"]
author: "adminKris"
guid: "eb46715d-a7a9-467e-8189-85d71ad06ddb"
redirect_from:
  - /PermaLink,guid,eb46715d-a7a9-467e-8189-85d71ad06ddb.aspx/
  - /CommentView,guid,eb46715d-a7a9-467e-8189-85d71ad06ddb.aspx/
  - /AttributesAdd.aspx/
  - /2006/08/29/AttributesAdd.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-10-23T07:49:40.435125-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

People that use ASP.NET know that it's very easy to use the Properties pane in visual studio to quickly set some properties on a server control. By default already a lot of such properties are made available but sometimes you just want something that just doesn't come out of the box. Luckely the WebControl class also provides the [Attributes property](http://msdn.microsoft.com/library/default.asp?url=/library/en-us/cpref/html/frlrfsystemwebuiwebcontrolswebcontrolclassattributestopic.asp) which is of type [AttributeCollection](http://msdn.microsoft.com/library/default.asp?url=/library/en-us/cpref/html/frlrfsystemwebuiattributecollectionclasstopic.asp). You can use the [Add method](http://msdn.microsoft.com/library/default.asp?url=/library/en-us/cpref/html/frlrfsystemwebuiattributecollectionclasstopic.asp) to add new attributes to your control.

To make it more clear I created a small demo page that I used to answer a question on the [ASP.NET forums](http://forums.asp.net/).

```html
<%@ Page Language="C#" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

   protected void Page_Load(object sender, EventArgs e)
   {
       ListBox1.Attributes.Add("ondblclick", "GetValue();");
   }
</script>

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
   <title>Untitled Page</title>
   <script type="text/ecmascript">
   function GetValue()
   {
       box = document.getElementById('ListBox1');
       x = box.options[box.selectedIndex].value;

       if(document.all)
           document.getElementById('Label1').innerText = x;
       else // FireFox doesn't implement the innerText property.
           document.getElementById('Label1').textContent = x;
   }
   </script>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       <asp:ListBox ID="ListBox1" runat="server">
           <asp:ListItem>One</asp:ListItem>
           <asp:ListItem>Two</asp:ListItem>
           <asp:ListItem>Three</asp:ListItem>
       </asp:ListBox></div>
       <asp:Label runat="server" ID="Label1" />
   </form>
</body>
</html>
```

On line 9 you can see that I add an attribute. In this case the ondblClick javascript event. This results, once rendered in a browser to have the ability to double click on an item and have the selected value set as being the text of the label control. The javascript function that accomplishes this task is on line 19 - 25.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (1)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>September 02, 2006</time></p>
<p>test</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
