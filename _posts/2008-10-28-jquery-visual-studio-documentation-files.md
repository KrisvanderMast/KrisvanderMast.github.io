---
layout: post
title: "jQuery Visual Studio documentation files"
date: 2008-10-28T01:29:43.906000-07:00
tags: ["Visual Studio", "jQuery", "Javascript", "Intellisense"]
author: "adminKris"
guid: "388af657-056e-4dfb-bb4d-e1e601bfc204"
redirect_from:
  - /PermaLink,guid,388af657-056e-4dfb-bb4d-e1e601bfc204.aspx/
  - /CommentView,guid,388af657-056e-4dfb-bb4d-e1e601bfc204.aspx/
  - /jQueryVisualStudioDocumentationFiles.aspx/
  - /2008/10/28/jQueryVisualStudioDocumentationFiles.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2008-10-29T05:20:38.890625-07:00
---

I just noticed that on the site of [jQuery](http://docs.jquery.com/Downloading_jQuery "jQuery") there’s now also [a download available](http://jqueryjs.googlecode.com/files/jquery-1.2.6-vsdoc.js "jQuery Visual Studio Intellisense") for having a much better intellisense experience. It’s actually a big js file with xml comment that Visual Studio can interpret but it can be used to power up the development experience. Also when you do reference this only do so while developing and don’t put this into production since it’s waaaay bigger than the minified version (or the packed one). So make sure that you set that into production instead.

Update: I just found out about these **[extra handy tips](http://blogs.msdn.com/webdevtools/archive/2008/10/28/rich-intellisense-for-jquery.aspx)** for adding the documented jQuery file to your pages.

Grz, Kris.
