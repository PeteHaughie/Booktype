Booktype
--------

Booktype makes it easier and quicker for authors, companies and organisations to edit and publish books. It imports DOCX or EPUB files, converts them into single-source HTML for online editing and proofreading, and uses CSS Paged Media to produce good-looking output for print, the open web, and almost any ebook reader, in seconds. Booktype facilitates collaborative, agile production across time zones and borders.

Booktype is built on the [Django](https://github.com/django/django) web framework and many great [Python libraries](https://github.com/booktype/Booktype/tree/master/requirements).

The Booktype user interface is being [translated into many languages](https://www.transifex.com/sourcefabric/booktype) by our [community of contributors](https://github.com/booktype/Booktype/blob/master/AUTHORS.txt). Your help with development or translation is always welcome!


Current development status
--------------------------

The current codebase targets Python 3 and Django 2.2 LTS.

- Python: `>=3.6` (`setup.py` currently advertises 3.6-3.8)
- Django: `>=2.2,<3.0`
- API schema tooling: `drf-yasg`
- Test status: the repository test entrypoint `tests/start_tests.sh` passes in the Python 3 development environment used for this migration work


Installation
------------

Installation instructions for Booktype on GNU/Linux and OS X can be found in the [Booktype user manual](https://sourcefabric.booktype.pro/booktype-24-for-authors-and-publishers/before-you-install/).

Files for installation using Docker can be found in the [Booktype-docker](https://github.com/booktype/booktype-docker) repository.

For local development, install the Python dependencies from `requirements/dev.txt` into a Python 3 virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements/dev.txt
```


More information
----------------

- Check the [#booktype](https://twitter.com/search?q=%23booktype) hashtag on Twitter, or follow us [@Booktypo](https://twitter.com/Booktypo)
- [Booktype issue tracker](https://dev.sourcefabric.org/browse/BK)
- [Booktype support forum](https://forum.sourcefabric.org/categories/booktype-support)
- [Booktype development forum](https://forum.sourcefabric.org/categories/booktype-development)
- [Booktype documentation forum](https://forum.sourcefabric.org/categories/booktype-documentation)
- [Developer documentation for Booktype](http://booktype.readthedocs.io/en/latest/)


How to contribute
-----------------

1. Fork the [booktype/Booktype](https://github.com/booktype/Booktype/) repository. Please see GitHub
   [help on forking](https://help.github.com/articles/fork-a-repo) or use this [direct link](https://github.com/booktype/Booktype/fork) to fork.
2. Clone your fork to your local machine.
3. Create a new [local branch](https://help.github.com/articles/creating-and-deleting-branches-within-your-repository/).
4. Run tests and make sure your contribution works correctly.
5. Create a [pull request](https://help.github.com/articles/creating-a-pull-request) with details of your new feature, bugfix or other contribution.
6. Sign and return the contributor agreement paperwork, either for an [individual](https://github.com/booktype/contributor-agreements/raw/master/individual-contributor-license-agreement.pdf), or an [entity](https://github.com/booktype/contributor-agreements/raw/master/entity-contributor-license-agreement.pdf) such as a company, university or other organisation. This paperwork gives us the right to use your work in Booktype, and makes it clear that you retain ownership of the copyright in your contribution. 


Testing
-----------------

Booktype uses [pytest](https://docs.pytest.org/en/latest/) and `pytest-django`, and the repository also keeps a Django test entrypoint under `tests/`.

To run tests:

1. Activate a Python 3 virtual environment with `requirements/dev.txt` installed.
2. Run the repository test script:

   ```bash
   cd tests
   PATH="../.venv/bin:$PATH" ./start_tests.sh
   ```

3. Or run targeted Django tests directly:

   ```bash
   cd tests
   PATH="../.venv/bin:$PATH" python manage.py test
   ```

4. For pytest-based runs from the project root:

   ```bash
   pytest
   ```

If you want pytest to print coverage information, run:

```bash
pytest --cov-report term-missing --cov=lib
```


License
-------

Booktype is licensed under the [GNU AGPL license](LICENSE.txt).
