ARG DATASCIENCE_IMAGE=jupyter4ing/datascience-notebook
ARG BUILD_DATE=202512

FROM $DATASCIENCE_IMAGE:$BUILD_DATE

RUN pip install --no-cache-dir \
    'jupyter-ai[all]==2.31.7' \
    'jupyter-fs[fsspec]' \
    's3fs' && \
    fix-permissions "${CONDA_DIR}" && \
    fix-permissions "/home/${NB_USER}"

#############################
### configure jupyter ai  ###
#############################
COPY --chown=root:${NB_GID} ipython_config.py /etc/ipython/

COPY --chown=${NB_UID}:${NB_GID} magics.py parsers.py ./
RUN export PYTHON_VERSION=$(python --version | grep -Po '\d.[\d]+') && \
    mv magics.py parsers.py "${CONDA_DIR}/lib/python$PYTHON_VERSION/site-packages/jupyter_ai_magics/"

############################
### configure jupyter fs ###
############################
RUN mkdir -p "/home/${NB_USER}/.config/fsspec"

USER root
RUN mkdir -p "/usr/local/etc/jupyter" && mkdir -p "${CONDA_DIR}/share/jupyter/lab/settings"
COPY jupyter_server_config.py /usr/local/etc/jupyter/
COPY jupyter_jupyter_ai_config.json /usr/local/etc/jupyter/
COPY overrides.json "${CONDA_DIR}/share/jupyter/lab/settings"

# workaround for https://github.com/boto/boto3/issues/4435#issuecomment-2648819900 -> check for updates for clean solution
ENV AWS_REQUEST_CHECKSUM_CALCULATION=when_required \
    AWS_RESPONSE_CHECKSUM_VALIDATION=when_required

USER ${NB_UID}
