# NLP
## Task's description

The goal of this project is to build an NLP-enriched News Intelligence platform. 

The platform connects to a news data source, detects the entities, detects the topic of the article, 
analyses the sentiment and performs a scandal detection analysis.

### In a few words
This is a scraping exercise, you access a website a browse is programatically and filter the needed data.
Here we scrap a news website (fortune) and we extract articles. 
0. Scrap a news website (https://www.bbc.com) and save at least 300 articles.
   - script to run: scripts/scraper_news.py
   - results: data/#.csv, where # is number from 0 to 7. The number corresponds how many days an article was published.

1. Detect companies and organizations entities ('ORG') mentioned in the articles.
   - see the notebook nlp_eneriched_news, section "Detect companies and organizations entities ('ORG')"
    
2. Build a classifier that learns to detect articles' topics. The classifier must have  score on test: > 95%
   - see the notebook topic_model. The model's score and learning curve are in the two last cells.
   - the model is saved as results/pickled/topic_classifier.pkl

3. Label each scrapped article by specific topics.
   - see the notebook nlp_eneriched_news, section "Detect topics of scrapped articles"

4. Detect the sentiment (positive, negative or neutral) of the articles.
   - see the notebook nlp_eneriched_news, section "Sentiment analysis"

5. Detect articles concerning an environmental disaster and save 10 the most scandal.
   - see the notebook nlp_eneriched_news, section "Scandal detection"

6. Show insights about the news' source (optional) 
   - see the notebook nlp_eneriched_news, section "Source analysis"

## Links
[subject] (https://github.com/01-edu/public/tree/master/subjects/ai/nlp-scraper)
[audit] (https://github.com/01-edu/public/tree/master/subjects/ai/nlp-scraper/audit)

## Running 
If you use Python virtual environment, you can set up the one from a file in the `environments` directory.
If you don't work with virtual environments or do not want to, you can use Docker image.
Or you can just read html version of the notebooks which you can find in results/html_notebook directory. 

### Virtual environment 

The virtual environment uses Python >=3.12 with the libraries:
  - numpy
  - pandas
  - matplotlib
  - jupyter
  - requests
  - beautifulsoup4
  - lxml
  - geckodriver
  - scikit-learn
  - nltk
  - spaCy
  - scipy=1.12.0rc1
  - tabulate
  - torch
  - transformers


1. Create an identical environment

   - using conda 
       - (creates an environment named 'sklearn'):
       `conda env create -f environment.yml`
       - activate the environment:
       `conda activate sklearn`
   OR
   - using pip:
     `pip install -r requirements.txt`

2. Run the notebook.

  `jupyter lab notebook/nlp_eneriched_news.ipynb`

### Docker
Run a script:
- on Windows:    `docker_run.bat`
- on Linux:      `docker_run.sh`
    
- If you use WSL on Windows 11, you can encounter the error "UtilAcceptVsock:250: accept4 failed 110" (I did :) ).
In this case run 
  - `pre_docker_run_4WSL_win11.sh`
   and then
  - `docker_run.sh`
    
If it is needed, give give execute permissions to the scripts:
- `chmod +x pre_docker_run_4WSL_win11.sh`
- `chmod +x docker_run.sh`

After the container runs, the script will show url to open jupyter in your browser. 
If it will not, in another terminal run `docker exec c-titanic jupyter server list`.

In jupyter on the left side you will see files list.
You can find the notebook `kaggle-titanic-kood-task.ipynb` in `notebook` directory.

## Author

Olena Budarahina ([obudarah](https://01.kood.tech/git/obudarah))