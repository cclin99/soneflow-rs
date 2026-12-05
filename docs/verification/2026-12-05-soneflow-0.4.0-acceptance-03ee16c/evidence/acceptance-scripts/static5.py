run('machine-path-review',['git','grep','-n','-I','-E',r'([A-Za-z]:[\\/](Users|soneflow|iso532)|<USER_HOME>/]+/|<USER_HOME>/]+/)','--','.',':!docs/verification'])
run('draft-wording',['git','grep','-n','-E','not yet announced as a public release|尚未對外宣布發布','--','README.md','README.zh-TW.md'])
run('community-templates',['git','ls-files','.github/ISSUE_TEMPLATE','.github/PULL_REQUEST_TEMPLATE.md'])
run('baseline-commit',['git','rev-parse','v0.3.0^{}'])
