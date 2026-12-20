---
layout: post
title: "CSS Friendly Adapters Beta 2 released"
date: 2006-09-09T08:10:00.031000-07:00
tags: ["ASP.NET", "Links", "CSSAdapters"]
author: "adminKris"
guid: "f6ed8406-65cd-42bd-aa38-8830c40a324e"
redirect_from:
  - /PermaLink,guid,f6ed8406-65cd-42bd-aa38-8830c40a324e.aspx/
  - /CommentView,guid,f6ed8406-65cd-42bd-aa38-8830c40a324e.aspx/
  - /CSSFriendlyAdaptersBeta2Released.aspx/
  - /2006/09/09/CSSFriendlyAdaptersBeta2Released.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-09-09T08:12:21.296875-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

Just found this on the blog of [Brian Goldfarb](http://blogs.msdn.com/bgold/archive/2006/09/08/746510.aspx). [Get the goods here](http://www.asp.net/cssadapters/).

A small overview of what's new in the Beta 2 release:

* More adapters
 + [GridView](http://www.asp.net/GridView.aspx)+ [Login](http://www.asp.net/Membership/Login.aspx)+ [ChangePassword](http://www.asp.net/Membership/ChangePassword.aspx)+ [PasswordRecovery](http://www.asp.net/Membership/PasswordRecovery.aspx)+ [CreateUserWizard](http://www.asp.net/Membership/CreateUserWizard.aspx)+ [LoginStatus](http://www.asp.net/Membership/LoginStatus.aspx)* Menu adapter now supports:
 + [Postback.](http://www.asp.net/WalkThru/WalkThrough.aspx#SimpleMenu)+ Static and dynamic item templates.+ [Distinct classes to mark the selected menu item, its parents and children](http://www.asp.net/WalkThru/WalkThrough.aspx#SimpleMenu)+ [Automatic masking of underlying peek-a-boo content (like <select> tags)](http://www.asp.net/Menu.aspx)* TreeView adapter now supports
 + [Checkboxes.](http://www.asp.net/WalkThru/WalkThrough.aspx#CheckboxesTreeView)+ [Populate-on-demand](http://www.asp.net/WalkThru/WalkThrough.aspx#PopulateOnDemandTreeView)+ [Postback (including emulation of the SelectedNodeChanged, TreeNodeCheckChanged and TreeNodePopulate events)](http://www.asp.net/WalkThru/WalkThrough.aspx#SimpleTreeView)+ [Automatic re-expansion to the selected node upon postback](http://www.asp.net/WalkThru/WalkThrough.aspx#SimpleTreeView)+ [Distinct classes to mark the selected menu item, its parents and children](http://www.asp.net/WalkThru/WalkThrough.aspx#SimpleTreeView)* Dozens and dozens of fixes and enhancements requested via the [forum](http://forums.asp.net/1018/ShowForum.aspx).

Grz, Kris.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (2)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://vaultofthoughts.net" rel="nofollow ugc noopener">Michal Talaga</a></strong> &middot; <time>October 03, 2006</time></p>
<p>Some time ago I was looking at the implementation of some of the standard controls provided with .NET Framework. From what I have seen it is not a mystery why it takes so long to release the CSS Friendly adapters for the controls.<br>
The problem is that adapters let you change the way the controls are rendered. The problem is however that often the original Render method has a lot of logic that should not be there and it has to be somehow replaced with what the new adapters do.<br>
Nevertheless I'm happy that the control adapters are here :-)</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>October 03, 2006</time></p>
<p>Hi,<br>
<br>
you might also be interested in this article <a href="http://msdn.microsoft.com/msdnmag/issues/06/10/ExtremeASPNET/default.aspx" rel="nofollow ugc noopener">Extreme ASP.NET: Control Adapters</a>.</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
