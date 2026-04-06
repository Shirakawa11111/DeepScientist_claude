# Snapshot file
# Unset all aliases to avoid conflicts with functions
unalias -a 2>/dev/null || true
# Functions
__conda_activate () {
	if [ -n "${CONDA_PS1_BACKUP:+x}" ]
	then
		PS1="$CONDA_PS1_BACKUP" 
		\unset CONDA_PS1_BACKUP
	fi
	\local ask_conda
	ask_conda="$(PS1="${PS1:-}" __conda_exe shell.posix "$@")"  || \return
	\eval "$ask_conda"
	__conda_hashr
}
__conda_exe () {
	(
		"$CONDA_EXE" $_CE_M $_CE_CONDA "$@"
	)
}
__conda_hashr () {
	if [ -n "${ZSH_VERSION:+x}" ]
	then
		\rehash
	elif [ -n "${POSH_VERSION:+x}" ]
	then
		:
	else
		\hash -r
	fi
}
__conda_reactivate () {
	echo "'__conda_reactivate' is deprecated and will be removed in 25.9. Use '__conda_activate reactivate' instead." >&2
	__conda_activate reactivate
}
conda () {
	\local cmd="${1-__missing__}"
	case "$cmd" in
		(activate | deactivate) __conda_activate "$@" ;;
		(install | update | upgrade | remove | uninstall) __conda_exe "$@" || \return
			__conda_activate reactivate ;;
		(*) __conda_exe "$@" ;;
	esac
}

# setopts 2
setopt nohashdirs
setopt login

# aliases 2
alias run-help=man
alias which-command=whence

# exports 71
export CODEX_CI=1
export CODEX_HOME=/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001/.ds/codex-home
export CODEX_INTERNAL_ORIGINATOR_OVERRIDE='Codex Desktop'
export CODEX_MANAGED_BY_NPM=1
export CODEX_SANDBOX_NETWORK_DISABLED=1
export CODEX_SHELL=1
export CODEX_THREAD_ID=019d5993-77de-7bc3-854a-66858817dd26
export COLORTERM=''
export COMMAND_MODE=unix2003
export CONDA_DEFAULT_ENV=base
export CONDA_EXE=/opt/homebrew/anaconda3/bin/conda
export CONDA_PREFIX=/opt/homebrew/anaconda3
export CONDA_PROMPT_MODIFIER='(base) '
export CONDA_PYTHON_EXE=/opt/homebrew/anaconda3/bin/python
export CONDA_SHLVL=1
export DEEPSCIENTIST_CODEX_YOLO=1
export DEEPSCIENTIST_HOME=/Users/bojingkai/Desktop/Oxford/DeepScientist
export DEEPSCIENTIST_LAUNCHER_PATH=/opt/homebrew/lib/node_modules/@researai/deepscientist/bin/ds.js
export DEEPSCIENTIST_NODE_BINARY=/opt/homebrew/Cellar/node/24.7.0/bin/node
export DEEPSCIENTIST_REPO_ROOT=/opt/homebrew/lib/node_modules/@researai/deepscientist
export DEEPSCIENTIST_UV=/Users/bojingkai/.local/bin/uv
export DISABLE_AUTO_UPDATE=true
export DISPLAY=/private/tmp/com.apple.launchd.c5YVuh40Hr/org.xquartz:0
export DS_ACTIVE_ANCHOR=idea
export DS_AGENT_ROLE=idea
export DS_CONVERSATION_ID=quest:002
export DS_DAEMON_ID=5fce372b-a712-4ff7-b1b7-ee3b31893e0d
export DS_DAEMON_MANAGED_BY=ds-launcher
export DS_HOME=/Users/bojingkai/Desktop/Oxford/DeepScientist
export DS_QUEST_ID=002
export DS_QUEST_ROOT=/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002
export DS_RUN_ID=run-d0bb1ebf
export DS_TEAM_MODE=single
export DS_TURN_INTENT=continue_stage
export DS_TURN_MODE=stage_execution
export DS_TURN_REASON=auto_continue
export DS_UI_AUTH_ENABLED=0
export DS_WORKTREE_ROOT=/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001
export GH_PAGER=cat
export GIT_PAGER=cat
export GSETTINGS_SCHEMA_DIR=/opt/homebrew/anaconda3/share/glib-2.0/schemas
export GSETTINGS_SCHEMA_DIR_CONDA_BACKUP=''
export HOME=/Users/bojingkai
export HOMEBREW_CELLAR=/opt/homebrew/Cellar
export HOMEBREW_PREFIX=/opt/homebrew
export HOMEBREW_REPOSITORY=/opt/homebrew
export INFOPATH=/opt/homebrew/share/info:/opt/homebrew/share/info:/opt/homebrew/share/info:
export LANG=C.UTF-8
export LC_ALL=C.UTF-8
export LC_CTYPE=C.UTF-8
export LOGNAME=bojingkai
export LaunchInstanceID=A4108539-0DBD-4699-B800-18BCBAAE52D0
export MallocNanoZone=0
export NO_COLOR=1
export OSLogRateLimit=64
export PAGER=cat
export RUST_LOG=warn
export SECURITYSESSIONID=1e871
export SHELL=/bin/zsh
export SSH_AUTH_SOCK=/private/tmp/com.apple.launchd.W3HPVI4dn7/Listeners
export TERM=dumb
export TMPDIR=/var/folders/kh/fz1ggjms40z2b359xswxkmz80000gn/T/
export USER=bojingkai
export XPC_FLAGS=0x0
export XPC_SERVICE_NAME=0
export ZSH_TMUX_AUTOSTART=false
export ZSH_TMUX_AUTOSTARTED=true
export _CE_CONDA=''
export _CE_M=''
export __CFBundleIdentifier=com.openai.codex
export __CF_USER_TEXT_ENCODING=0x1F5:0x19:0x34
