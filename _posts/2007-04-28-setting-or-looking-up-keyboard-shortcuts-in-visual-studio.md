---
layout: post
title: "Setting or looking up keyboard shortcuts in Visual Studio"
date: 2007-04-28T04:44:52.352375-07:00
tags: ["Visual Studio", "Tutorial"]
author: "adminKris"
guid: "bc7f705d-b894-4438-a7a4-7ca53ebffa3f"
redirect_from:
  - /PermaLink,guid,bc7f705d-b894-4438-a7a4-7ca53ebffa3f.aspx/
  - /CommentView,guid,bc7f705d-b894-4438-a7a4-7ca53ebffa3f.aspx/
  - /SettingOrLookingUpKeyboardShortcutsInVisualStudio.aspx/
  - /2007/04/28/SettingOrLookingUpKeyboardShortcutsInVisualStudio.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2007-04-28T04:48:28.618000-07:00
image:
  path: /images/posts/2007-04-28-setting-or-looking-up-keyboard-shortcuts-in-visual-studio.png
  alt: "Setting or looking up keyboard shortcuts in Visual Studio"
---

As a moderator on the ASP.NET I often see a request for a certain keyboard shortcut to do a specific thing. Since I like shortcuts myself and use them very often I wanted to provide a little how to here:

First you go to Tools | Customize and click the button Keyboard...

The following screen appears:

[![](/images/keyboardcustomization_thumb-7.png)](/images/keyboardcustomization-11.png)

If you want to check out which shortcut corresponds to which command you can point the cursor to the textbox at **1**. There you can type in the keyboard shortcut like ctrl + K, ctrl + D. In the dropdownlist at the bottom you can then see where the shortcut is used at that moment like in the following figure:

[![](/images/keyboardcustomization2_thumb-1.png)](/images/keyboardcustomization2-3.png)

You can clearly see that the command in the Text editor, that's where you type your code, is the Edit.FormatDocument which outlines your code properly.

The other way around can also be done. If you type into **2** the command you're after, in my example Edit.FormatDocument you get to see which shortcut combination in the dropdownlist right underneath it (Shortcuts for selected command). If you're not satisfied with it you can then, in textbox 1, type in your own shortcut combination and click the Assign button.

If you want to fine grain where a certain keyboard combination is used you can select where to use it in the dropdownlist "Use new shortcut in".

Grz, Kris.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (1)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://gabriel.lozano-moran.name" rel="nofollow ugc noopener">Gabriel Lozano-Moran</a></strong> &middot; <time>April 28, 2007</time></p>
<p>Hello Kris, it is also possible that the same shortcuts are associated to different commands, this depend on the context within they are being used. To the left of (1) on your screencap is a pulldown where you can select which editor and so on.</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
