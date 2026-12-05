return '20201022.65'  -- Jeffrey's Picasa Face Data Import Plugin

--[[----------------------------------------------------------------------------

Version History:

20201022.65 -- <p>Updates for Lr10.</p>

20191121.65 -- <p>Updates for Lr9.</p>

20181020.64	-- <p>Update for Lr8.</p>
               <p>Clicking on the version number in the Plugin Manager now copies version info to the clipboard</p>

20171019.63 -- <p>Oops, more Lr7 stuff.</p>

20171019.62 -- <p>Updates for Lightroom 7</p>
               <p>Switch the log-sending mechanism to https.</p>

20160207.61	-- <p>Try to avoid yet another place where Lightroom gets hung because it can't handle certain kinds of dialogs at the same time.</p>

20150206.60 -- <p>In the POODLE-vunerability dialog, display a raw URL of a page on my site that discusses the issue, so that folks can be independently sure that the dialog is indeed from me and not malware.</p>

20141125.59 -- <p>Fixed crashes when reading some large Picasa databases.</p>
               <p>Added a progress-bar indicator while reading the database, and allow the read to be canceled.</p>

20141120.58 -- <p>Completely redid the interface to Picasa's data. The plugin no longer cares about the ".ini" files,
               and instead just groks Picasa's (wildly cryptic and circa-1970s) database.
               This makes the plugin much more robust because modern versions of Picasa didn't always keep the INI files up to date.</p>

20141119.57 -- Added some debug logging

20141019.56 -- Windows Only: Add a one-time check for the POODLE security vulnerability, and alert the user if it exists.

20140902.55 -- New build system

20140731.54 -- Registration fix for Lr5.6

20140720.53 -- More Creative-Cloud support.

20140715.52 -- <p>Fixed an issue with Creative-Cloud revalidation.</p>

20140712.51 -- <p>Lr5.5 and later Creative-Cloud installs can now revalidate themselves if needed.</p>

20140710.50 -- Sigh, had a bug in the Creative-Cloud support.

20140708.49 -- <p>Now supports Lr5.5+ Creative-Cloud Installs.</p>

20140704.48 -- Sigh, introduced an error for some folks with the rebuild the other day.

20140630.47 -- Build-system update

20140622.46 -- <p>Added an "Expunge Plugin Data" section to the plugin manager, to allow plugin data to be cleared from the catalog.</p>

20140422.45 -- <p>Fixed a bug in the "smoother revalidation" stuff recently added.</p>

20140417.44 -- <p>Make the revalidation process smoother, especially for folks using Lr5.4 and later.</p>

20130613.43 -- Better support for plugin revalidation.

20130611.42 -- Yet another Lr5 update

20130610.41 -- Final update for Lr5

20130501.40 -- Update for Lr5

20130412.39 -- Build system update.

20130328.38 -- Fix for the registration system.

20130311.37 -- Worked around an intermittent problem in Lightroom that caused the plugin to wedgie in the plugin manager

20130209.36 -- More build-system maintenance

20130206.35 -- Tweak for my registration system

20120906.33 -- Added the ability to bulk set/clear the "Include on Export" flag for all face keywords.

20120608.32 -- Fix an "attempt to perform arithmetic on field" error.

20120526.31 -- <p>Update to handle the Mac App Store version of Lightroom.</p>

               <p>Tweak for Lr4.1RC2.</p>

               <p>Enhanced the send-log dialog to hopefully make reports more meaningful to me,
               yielding, I hope, the ability to respond more sensibly to more reports.</p>

20120330.30 -- Update to handle 4.1RC

20120309.29 -- Had broken registrations in Lr2; Update to the debug logging to better track down timing issues that might arise.

20120302.28 -- <p>More on the march toward Lr4, including upheaval in the code to handle  Lightroom APIs being discontinued in Lr4.</p>
               <p>Fixed "attempt to index a boolean value" error.</p>

20120114.27 -- More tweaks for Lr4b

20120112.26	-- <p>Update for Lr4 beta: explain in the plugin manager that the plugin can't be registered in the beta.</p>

20111210.25 -- <p>Had issues with the registration button sometimes not showing.</p>
               <p>When doing a plugin upgrade, offer the ability to flush all the old copies of the plugin.</p>

	           <p>Added a system-clock check and reports to the user if the system clock is more than a minute out of
	           date. An incorrect system clock can cause problems with various kinds of communication and authentication
	           with some of my plugins, so I've just gone ahead and added this to every plugin.</p>

20110813.24 -- Handle the situation where Lightroom has raw+JPG, but Picasa has only JPG.

20110403.23 -- If the plugin can't find the Picasa db3 files where it was told, give the user a chance to change
               the location. Duh!

20110324.22 -- Added a new setting to allow face keywords to remain even if the face is no longer referenced in Picasa,
               allowing you to tweak the face data manually.

20110206.21 -- Also check for face data in a folder's "Picasa.ini" (sans leading dot), since old versions of Picasa
               used that.  Added some extra debug logging to try to track down a db-load issue.

20110113.20 -- Fixed the plugin crash... the plugin wouldn't have worked for those with nested keywords, sorry. Fixed.

20110109.19 -- Add some debug logging to track down a plugin crash.

20101222.18 -- Rather than accumulate keyword changes until the end of the operation, write them to the catalog
               in small lumps as the face-data import goes on. This has the drawback of potentially littering
               the undo stack with many operations, but it avoids a potentially long period of "lockup" once
               all photos have been scanned.

20101222.17 -- Yikes, was too aggressive in cleaning up unused face keywords, and was actually removing
               all non-face keywords(!). Fixed.

20101221.16 -- Fixed the text in the progress bar.

20101221.15 -- Turns out that I was not reading the Picasa data properly, missing on average 1/16th of the names.
               Fixed.

20101221.14 -- Now manages names with real keywords. Now requires Lr3.3.

20101220.13 -- Final version for Lr2. Subsequent versions will require Lr3.3 or later.

20100829.12 -- Made the revalidation process much simpler, doing away with the silly need for a revalidation file.

20100820.11 -- Discovered a bug in my plugin build system that caused horribly difficult-to-track-down errors in one plugin,
               so am pushing out rebuilt versions of all plugins just in case.

20100625.10 -- Yikes, shaking out some more build issues.

20100624.9 -- Discovered a nasty build bug; pushing a new version in case it affects this plugin.

20100325.8 -- Remove the expiration... sorry, that had been left over from testing.

20100215.7 -- My bad, sorry, hadn't tested the previous fix on Windows.

20100212.6 -- <p>Add a dialog that allows the user to specify where the Picasa "db3" folder is on their system, for when
              the plugin can't figure it out on its own.</p>

              <p>Completely changed how the one-click upgrade applies the newly-downloaded zip file, in the hopes that
              it'll work for more people. Rather than unzipping over the old copy, it now unzips to a temporary folder,
              then moves the old folder out of the way and the new folder into place. Prior versions' folders are now
              maintained (with the version number in the folder) in case you want to revert a version; you may want to
              clear them out from time to time. Of course, it won't take affect until you try to upgrade <i>after</i>
              having upgraded to or beyond this version.</p>

20091224.5 -- Turns out that there's a Lightroom limit to the length of names I can record for a photo, so to avoid
              errors, I've taken the equally unappealing option of lopping off the name list at its maximum value (511
              bytes).

20091216.4 -- Okay, tried to be just a bit less stupid about looking for the "db3" folder.

20091216.2 -- Updated "db3" location for Win7.

20091215.1 -- Initial Public Release.


--]]----------------------------------------------------------------------------
