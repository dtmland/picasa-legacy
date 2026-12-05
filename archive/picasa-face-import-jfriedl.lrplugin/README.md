# Picasa Face Import for Lightroom

This plugin imports face data from Google's Picasa photo-management application. Picasa was discontinued by Google in 2016. This plugin remains available, but development has ceased.

The plugin works in Lightroom Classic and older Lightroom versions as far back as Lightroom 3, though some features depend on the Lightroom version.

The same download works for Windows and Mac. See the download link and installation instructions in the upper-right section of the project page.

## Picasa Setup

Prior versions of this plugin required Picasa's **Store face tags in image files** option to be disabled. As of plugin version **20141120.58**, this setting no longer matters.

## Using the Plugin

Before importing face data for the first time, choose **File > Plugin Extras > Picasa Face-Data Settings** and select whether face-related keywords created by the plugin should be marked **Included on Export**. By default, they are not.

After completing face-recognition work in Picasa, select the same images in Lightroom and choose **File > Plugin Extras > Import Picasa Face Data**. The plugin creates and maintains a list of face-name keywords under the parent keyword **Picasa Faces**.

The plugin matches images by filename and path, so Picasa and Lightroom must be working with the exact same image files, not merely identical copies.

If you change an image's faces in Picasa, run the face-data import again in Lightroom to read the new data.

## Keyword Maintenance

You may move or rename the **Picasa Faces** parent keyword, but generally should not rename or move child keywords that the plugin creates under it. The plugin creates keywords with names from the Picasa database and assigns or unassigns them to photos as appropriate.

During a face-data import, the plugin ensures that every name referenced by the selected photos has a similarly named child keyword under **Picasa Faces**, creating keywords as needed. For each photo, it also ensures that the photo has one child keyword for each Picasa-assigned name and no extra face keywords.

All face maintenance must therefore be done in Picasa:

- Adding, removing, or renaming face-related keywords in Lightroom does not change Picasa.
- Face-related changes made in Lightroom are lost the next time face data is imported for that photo.

### Renaming a Face

Renaming a face in Picasa is equivalent to deleting one face and adding another from this plugin's perspective. However, if you rename a face in Picasa and apply the same rename operation to the associated child keyword before the next face-data import, the renamed keyword will be used as expected.

This will not matter for most users, but it is important if you have customized keyword settings, such as **Include on Export**, or created keyword synonyms.

## Count of Faces

The plugin stores one custom per-image metadata field, **Faces**, containing the number of faces registered for the photo.

- **Unknown**: the photo has not been subject to a face-data import.
- **None**, **1**, **2**, **3**, and so on: the number of faces found.

Use this field in the Library grid filter by selecting **Faces** in a Metadata column, or in smart collection rules.

## Availability

This plugin is distributed as donationware. It is available for free, and everyone can use it forever without cost. After six weeks, functionality is somewhat reduced unless the plugin is registered.

Registration is handled through PayPal. To register, pay the minimum 1-cent PayPal fee. Any amount beyond PayPal's sliding fees is an optional gift and is entirely appreciated.

## Version History

- **20201022.65** - Updates for Lightroom 10.
- **20191121.65** - Updates for Lightroom 9.
- **20181020.64** - Updates for Lightroom 8. Clicking the version number in the Plugin Manager now copies version information to the clipboard.
- **20171019.63** - Oops, more Lightroom 7 support.
- **20171019.62** - Updates for Lightroom 7. Switched the log-sending mechanism to HTTPS.
- **20160207.61** - Reduced another situation where Lightroom could hang while handling certain dialogs simultaneously.
- **20150206.60** - In the POODLE-vulnerability dialog, display a raw URL for a page on the author's site explaining the issue, allowing users to verify that the dialog is from the author and not malware.
- **20141125.59** - Fixed crashes when reading some large Picasa databases. Added a progress-bar indicator while reading the database and allowed the read to be canceled.
- **20141120.58** - Completely redesigned the interface to Picasa data. The plugin no longer reads INI files and instead reads Picasa's cryptic, legacy database. This improves robustness because modern Picasa versions did not always keep INI files up to date.
- **20141119.57** - Added some debug logging.
- **20141019.56** - Windows only: added a one-time POODLE security-vulnerability check and alert.
- **20140902.55** - Added a new build system.
- **20140731.54** - Registration fix for Lightroom 5.6.
- **20140720.53** - More Creative Cloud support.
- **20140715.52** - Fixed an issue with Creative Cloud revalidation.
- **20140712.51** - Lightroom 5.5 and later Creative Cloud installations can now revalidate themselves if needed.
- **20140710.50** - Fixed a bug in Creative Cloud support.
- **20140708.49** - Added support for Lightroom 5.5+ Creative Cloud installations.
- **20140704.48** - Fixed an error introduced by the rebuild.
- **20140630.47** - Build-system update.
- **20140622.46** - Added an **Expunge Plugin Data** section to the Plugin Manager, allowing plugin data to be cleared from the catalog.
- **20140422.45** - Fixed a bug in the recently added smoother-revalidation code.
- **20140417.44** - Made the revalidation process smoother for Lightroom 5.4 and later.
- **20130613.43** - Improved plugin revalidation support.
- **20130611.42** - Another Lightroom 5 update.
- **20130610.41** - Final Lightroom 5 update.
- **20130501.40** - Updated for Lightroom 5.
- **20130412.39** - Build-system update.
- **20130328.38** - Fixed the registration system.
- **20130311.37** - Worked around an intermittent Lightroom problem that caused the plugin manager to become wedged.
- **20130209.36** - More build-system maintenance.
- **20130206.35** - Tweaked the registration system.
- **20120906.33** - Added the ability to bulk set or clear the **Include on Export** flag for all face keywords.
- **20120608.32** - Fixed an "attempt to perform arithmetic on field" error.
- **20120526.31** - Added support for the Mac App Store version of Lightroom.
  - Tweaked support for Lightroom 4.1 RC2.
  - Enhanced the send-log dialog to produce more useful reports.
- **20120330.30** - Updated to handle Lightroom 4.1.
- **20120309.29** - Fixed registrations in Lightroom 2 and improved debug logging to track down timing issues.
- **20120302.28** - Continued work toward Lightroom 4, including handling discontinued Lightroom APIs.
  - Fixed an "attempt to index a boolean value" error.
- **20120114.27** - More tweaks for Lightroom 4 beta.
- **20120112.26** - Updated for Lightroom 4 beta, including a Plugin Manager explanation that the plugin cannot be registered in the beta.
- **20111210.25** - Fixed issues with the registration button sometimes not appearing.
  - When upgrading a plugin, offered the ability to remove old copies.
  - Added a system-clock check and warned users if the clock was more than a minute incorrect.
- **20110813.24** - Handled situations where Lightroom has RAW+JPEG but Picasa has only JPEG.
- **20110403.23** - If the plugin cannot find Picasa's `db3` files, give the user a chance to change their location.
- **20110324.22** - Added a setting allowing face keywords to remain when they are no longer referenced in Picasa, enabling manual adjustments to face data.
- **20110206.21** - Also checked for face data in a folder's `Picasa.ini` file (without a leading dot), as old Picasa versions used that format. Added debug logging to investigate database-loading issues.
- **20110113.20** - Fixed a plugin crash that affected users with nested keywords.
- **20110109.19** - Added debug logging to track down a plugin crash.
- **20101222.18** - Instead of accumulating keyword changes until the end, write them to the catalog in small batches during the import. This avoids a long lockup after scanning all photos, but may add many operations to the undo stack.
- **20101222.17** - Fixed an overly aggressive cleanup process that could remove all non-face keywords.
- **20101221.16** - Fixed the text in the progress bar.
- **20101221.15** - Fixed Picasa data parsing that had been missing approximately 1/16 of names.
- **20101221.14** - Added real keyword management. Requires Lightroom 3.3.
- **20101220.13** - Finalized the Lightroom 2 version. Later versions require Lightroom 3.3 or later.
- **20100829.12** - Simplified revalidation by removing the need for a revalidation file.
- **20100820.11** - Fixed a plugin build-system bug that caused difficult-to-track-down errors and rebuilt all plugins.
- **20100625.10** - Addressed additional build issues.
- **20100624.9** - Fixed a build bug and rebuilt this plugin.
- **20100325.8** - Removed plugin expiration that had been left over from testing.
- **20100215.7** - Fixed the previous fix on Windows.
- **20100212.6** - Added a dialog for specifying Picasa's `db3` folder when the plugin cannot find it.
  - Changed one-click upgrades to unzip downloads into a temporary folder, move the old plugin aside, and then place the new plugin in position. Prior versions are preserved in folders with version numbers.
- **20091224.5** - Accounted for Lightroom's limit on the length of names stored for a photo by truncating the name list to its maximum of 511 bytes.
- **20091216.4** - Improved Picasa `db3` folder detection.
- **20091216.2** - Updated the `db3` location for Windows 7.
- **20091215.1** - Initial public release.
