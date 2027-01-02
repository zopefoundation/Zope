Change log
==========

These are all changes for Zope 6.

The change log for Zope 4 is at
https://github.com/zopefoundation/Zope/blob/4.x/CHANGES.rst.
The change log for Zope 5 is at
https://github.com/zopefoundation/Zope/blob/5.x/CHANGES.rst.

7.0 (unreleased)
----------------

- Update the ZMI to Bootstrap 6.0.0 and jQuery 4.1.0. Existing Bootstrap
  4 class names used by Zope templates remain supported by the ZMI stylesheet;
  Bootstrap 6 markup and JavaScript APIs are still required for components
  such as dialogs and menus.

- Prevent ZMI dialog help text from being reinterpreted as HTML.

6.5 (unreleased)
----------------

- Raise ``BadRequest`` instead of ``KeyError`` for a ``multipart/form-data``
  request without a ``boundary`` parameter.
  (`#1314 <https://github.com/zopefoundation/Zope/issues/1314>`_)

- Update to newest compatible versions of dependencies.

- Added dark mode styles for the ZMI.


6.4 (2026-12-01)
----------------

- Make loading unresolvable objects from the ZODB safer by removing ``exec``.

- Prevent XSS by quoting object titles in the ZMI page header title field
  and in the default content for newly-added DTML Documents and Methods.

- Send no body with HEAD responses, also when the published object has no
  ``HEAD`` method of its own, like browser views.  Before, the WSGI server got
  the body of GET, and read and sent a streamed file completely, which blocked
  a worker thread when the client stopped reading after the headers.
  (`#1310 <https://github.com/zopefoundation/Zope/issues/1310>`_)

- Answer a request parameter that cannot be converted, like
  ``?num:int=text``, with BadRequest/400 instead of an unhandled
  ``ValueError``.
  (`#1312 <https://github.com/zopefoundation/Zope/issues/1312>`_)

- Fix ZMI Import/Export using default directories instead of the ones from
  ``zope.conf`` when ``OFS.ObjectManager`` is imported before Zope reads its
  configuration, for example by a WSGI filter in the PasteDeploy pipeline.
  The import did not find ``.zexp`` files in the instance's ``import``
  directory, the export wrote to the default ``clienthome``, and
  ``zmi-bookmarkable-urls`` had no effect.
  ``OFS.ObjectManager.CONFIG`` is deprecated, use
  ``App.config.getConfiguration()`` instead.
  (`#1308 <https://github.com/zopefoundation/Zope/issues/1308>`_)

- Freeze security declarations when Zope has started.
  After this, no code can make more modules, classes or types
  accessible from restricted code, for example with ``allow_module`` or
  ``allow_class``.  Dangerous modules like ``os`` and ``subprocess`` that are
  fully accessible from restricted code are logged as a warning.

- Update to newest compatible versions of dependencies.

- Answer a request whose path is not valid UTF-8 with BadRequest/400 instead
  of an unhandled ``UnicodeDecodeError``.
  (`#1249 <https://github.com/zopefoundation/Zope/issues/1249>`_)


6.3 (2026-10-22)
----------------

- Update to newest compatible versions of dependencies.
  This includes dependency updates to mitigate the eMudhra Intermediate CA
  compromise (see https://emudhra.we-have-a-problem.com/)

- Add support for Python 3.15.

- Drop support for Python 3.10.


6.2 (2026-08-05)
----------------

- Disable XML-RPC request support by default.
  The protocol is rarely used and disabling it reduces the potential for
  abuse. Set ``enable-xmlrpc`` to ``on`` in the Zope configuration if you
  really need XML-RPC support.

- Update to newest compatible versions of dependencies.

- Switch to Trusted Publishing for publishing packages to PyPI.


6.1 (2026-04-22)
----------------

- Update to newest compatible versions of dependencies.

- Use ZODB new ``class_factory`` parameter to fix registration of ZODB class
  factory sometimes not beeing effective.
  See `ZODB issue #420 <https://github.com/zopefoundation/ZODB/issues/420>`_.


6.0 (2026-03-04)
----------------

- Fix bad calls to ``str`` in ZMI DTML templates to prevent name shadowing.
  (`#1285 <https://github.com/zopefoundation/Zope/issues/1285>`_)

- Update to newest compatible versions of dependencies.


6.0b2 (2026-01-15)
------------------

- Update to newest compatible versions of dependencies.

- Fix installation of console scripts.


6.0b1 (2025-11-22)
------------------

- Replace ``pkg_resources`` namespaces with PEP 420 native namespaces.
  This change requires using ``zc.buildout`` version 5.

- Drop support for Python 3.9.

- Switch from `z3c.checkversions` to `plone.versioncheck` to detect outdated
  dependency pins as `z3c.checkversions` no longer works and seems abandoned.
  See https://github.com/zopefoundation/z3c.checkversions/issues/32

- Update to newest compatible versions of dependencies.

- Enable multipart/form-data and application/x-www-form-urlencoded support
  for PATCH requests.
