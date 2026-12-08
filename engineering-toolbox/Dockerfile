ARG OPENBLAS_VERSION="0.3.30"
ARG OPENMPI_VERSION="5.0.8"
ARG HDF5_VERSION="1.14.6"
ARG FFTW_VERSION="3.3.10"
ARG CGNS_VERSION="4.4.0"
ARG PARAVIEW_VERSION="5.13.3"
ARG HUB_VERSION=4.0.2

FROM ubuntu:24.04

# taken from jupyter docker stacks foundation image, 2026/04
ARG NB_USER="jovyan"
ARG NB_UID=1000
ARG NB_GID=100
# Fix: https://github.com/hadolint/hadolint/wiki/DL4006
# Fix: https://github.com/koalaman/shellcheck/wiki/SC3014
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Do basic setup and installation as root
USER root

# Configure system environment:
# - Use timezone (TZ) of Berlin as default
# - Suppress user-interaction during package installation (e.g. timezone configuration dialog of tzdata)
# - Set default locale for consistent build behavior and enabled non-ASCII keys (e.g. Umlaute): C = computer language, UTF-8 = utf8-encoding
# - Set bash as default shell (especially for the terminal in Jupyter notebooks)
ENV TZ=Europe/Berlin \
    DEBIAN_FRONTEND=noninteractive \
    LC_ALL=C.UTF-8 \
    LANG=C.UTF-8 \
    SHELL=/bin/bash
ENV NB_USER=${NB_USER} \
    NB_UID=${NB_UID} \
    NB_GID=${NB_GID} \
    PIP_VENV_DIR=/opt/pip-venv \
    HOME="/home/${NB_USER}"
# To find installed software in the terminal, put /opt/bin to PATH
ENV PATH="/opt/bin:$PATH"
# Enable JupyterLab in container, configure PyVista/Trame for remote Jupyter environment
ENV JUPYTER_ENABLE_LAB=yes \
    PYVISTA_TRAME_SERVER_PROXY_PREFIX='/proxy/'

# Setup required packages
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    # Utility \
    vim nano tzdata tree eog git git-lfs wget curl tar bzip2 build-essential \
    # Cmake, fortran, python \
    cmake cmake-curses-gui gfortran zlib1g-dev python3-dev python3-pip python3-venv python-is-python3 \
    # PyHOPE \
    libxft-dev libxfixes3 \
    # ParaView setup \
    mesa-common-dev libglu1-mesa-dev libgl1-mesa-dev libegl1-mesa-dev \
    qtbase5-dev qt5-qmake libqt5x11extras5-dev libqt5opengl5-dev libqt5help5 qtbase5-dev-tools qttools5-dev qtxmlpatterns5-dev-tools libqt5svg5-dev \
    # OpenFoam \
    gnupg lsb-release \
    # xcling \
    software-properties-common \
    # VNC server (TigerVNC) and the actual Linux Desktop environment (Xubuntu) \
    nodejs npm dbus-x11 \
    tigervnc-standalone-server \
    xfce4 xfce4-panel xfce4-session xfce4-settings xorg xubuntu-icon-theme fonts-dejavu \
    # xclip is added as jupyter-remote-desktop-proxy's tests requires it \
    xclip \
    # Jupyter foundation image \
    netbase sudo tini \
    # Jupyter base image \
    fonts-liberation pandoc run-one && \
    # Disable the automatic screenlock since the account password is unknown \
    apt-get -y -qq remove xfce4-screensaver && \
    # Clean image \
    apt-get clean -y && apt-get autoremove -y --purge && rm -rf /var/lib/apt/lists/*

# Setup OpenBLAS, ensure cross-platform portability by building library for multiple targets and detecting CPU at runtime (DYNAMIC_ARCH=ON)
ARG OPENBLAS_VERSION
RUN cd /tmp && wget https://github.com/OpenMathLib/OpenBLAS/archive/refs/tags/v${OPENBLAS_VERSION}.tar.gz && \
    tar -xvf v${OPENBLAS_VERSION}.tar.gz && \
    cd OpenBLAS-${OPENBLAS_VERSION} && \
    mkdir build && cd build && \
    cmake -DCMAKE_INSTALL_PREFIX=/opt -DDYNAMIC_ARCH=ON .. && \
    make -j$(nproc) && cmake --install . && \
    cd /tmp && rm -rf OpenBLAS* && rm -rf v${OPENBLAS_VERSION}.tar.gz

# Setup OpenMPI
ARG OPENMPI_VERSION
RUN cd /tmp && wget https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-${OPENMPI_VERSION}.tar.bz2 && \
    tar -xvf openmpi-${OPENMPI_VERSION}.tar.bz2 && \
    cd openmpi-${OPENMPI_VERSION} && \
    ./configure --prefix=/opt && \
    make -j$(nproc) && make install && \
    ldconfig && \
    cd /tmp && rm -rf openmpi*

# Setup HDF5
ARG HDF5_VERSION
RUN cd /tmp && wget https://github.com/HDFGroup/hdf5/releases/download/hdf5_${HDF5_VERSION}/hdf5-${HDF5_VERSION}.tar.gz && \
    tar -xvf hdf5-${HDF5_VERSION}.tar.gz && \
    cd hdf5-${HDF5_VERSION} && \
    mkdir build && cd build && \
    cmake -DCMAKE_INSTALL_PREFIX=/opt \
    -DHDF5_BUILD_FORTRAN=ON \
    -DHDF5_ENABLE_PARALLEL=ON \
    -DHDF5_USE_ZLIB_STATIC=ON \
    -DZLIB_USE_EXTERNAL=ON \
    .. && \
    make -j$(nproc) && cmake --install . && \
    cd /tmp && rm -rf hdf5*

# Setup FFTW
ARG FFTW_VERSION
RUN cd /tmp && wget https://fftw.org/fftw-${FFTW_VERSION}.tar.gz && \
    tar -xvf fftw-${FFTW_VERSION}.tar.gz && \
    cd fftw-${FFTW_VERSION} && \
    ./configure --prefix=/opt && \
    make -j$(nproc) && make install && \
    cd /tmp && rm -rf fftw*

# Setup CGNS
ARG CGNS_VERSION
RUN cd /tmp && wget https://github.com/CGNS/CGNS/archive/refs/tags/v${CGNS_VERSION}.tar.gz && \
    tar -xvf v${CGNS_VERSION}.tar.gz && \
    cd CGNS-${CGNS_VERSION} && \
    mkdir build && cd build && \
    cmake -DCMAKE_INSTALL_PREFIX=/opt \
    -DCGNS_ENABLE_FORTRAN=ON \
    -DCGNS_ENABLE_64BIT=ON \
    -DCGNS_BUILD_SHARED=OFF \
    -DCGNS_USE_SHARED=OFF \
    -DCMAKE_BUILD_TYPE=Release \
    -DCGNS_BUILD_CGNSTOOLS=OFF \
    -DCGNS_ENABLE_HDF5=ON \
    -DHDF5_NEED_MPI=ON \
    -DCGNS_ENABLE_PARALLEL=OFF \
    -DCGNS_ENABLE_TESTS=OFF \
    -DCMAKE_SKIP_RPATH=ON \
    .. && \
    make -j$(nproc) && make install && \
    cd /tmp && rm -rf v* CGNS-*

# Setup ParaView
ARG PARAVIEW_VERSION
# Ubuntu24 apt-repository provides v5.11.2 which suffers from XML-parsing bug (https://discourse.paraview.org/t/i-cannot-read-a-vtp-file-i-could-open-yesterday-can-someone-try-to-open-it/13938)
# -> bug should be fixed as of May '24
COPY FileParser_5_9_0.patch .
RUN cd /tmp && wget "https://www.paraview.org/files/v${PARAVIEW_VERSION%??}/ParaView-v${PARAVIEW_VERSION}.tar.gz" && \
    tar -xvf ParaView-v${PARAVIEW_VERSION}.tar.gz && \
    cd ParaView-v${PARAVIEW_VERSION} && \
    mv ../../FileParser_5_9_0.patch . && patch -p0 < FileParser_5_9_0.patch && \
    mkdir build && cd build/ && \
    cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -DPARAVIEW_USE_MPI=ON \
    -DPARAVIEW_INSTALL_DEVELOPMENT_FILES=ON \
    -DPARAVIEW_USE_PYTHON=ON \
    -DVTK_MODULE_USE_EXTERNAL_VTK_hdf5=ON \
    -DHDF5_IS_PARALLEL=ON \
    -DHDF5_DIR=/opt/cmake \
    -DCMAKE_INSTALL_PREFIX=/opt \
    ../ && \
    make -j $(nproc) && make install && \
    cd /tmp && rm -rf ParaView*

# Add examples for paraview visualizations
# From: https://www.paraview.org/files/data/ParaViewTutorialData-20220629.tar.gz    
RUN mkdir /examples && cd /examples && \
    wget https://www.paraview.org/files/data/ParaViewTutorialData-20220629.tar.gz && \
    tar -xvf ParaViewTutorialData-20220629.tar.gz --strip-components=1

# Setup OpenFoam
# From: https://gitlab.com/openfoam/core/openfoam/-/wikis/precompiled/debian
RUN curl -s https://dl.openfoam.com/add-debian-repo.sh | bash && \
    apt-get update && apt-get install -y openfoam2412 && \
    apt-get clean -y && apt-get autoremove -y --purge && rm -rf /var/lib/apt/lists/*
# Add OpenFoam environment
RUN echo "source /usr/lib/openfoam/openfoam2412/etc/bashrc" >> /etc/bash.bashrc

###
##
# Configuring jupyter
##
###

# following four commands taken from jupyter docker stacks foundation image, 2026/04
# CONDA_DIR replaced by PIP_VENV_DIR

# Copy a script that we will use to correct permissions after running certain commands
COPY --chmod=a+rx fix-permissions.sh /usr/local/bin/fix-permissions
# for application menu put into /usr/share/applications/
COPY --chmod=755 ./nfdi-branding/xfce/ParaView.desktop /etc/skel/Desktop/

# Enable prompt color in the skeleton .bashrc before creating the default NB_USER
# hadolint ignore=SC2016
RUN sed -i 's/^#force_color_prompt=yes/force_color_prompt=yes/' /etc/skel/.bashrc

# Delete existing user with UID="${NB_UID}" if it exists
# hadolint ignore=SC2046
RUN if grep -q "${NB_UID}" /etc/passwd; then \
        userdel --remove $(id -un "${NB_UID}"); \
    fi

# Create "${NB_USER}" user (`jovyan` by default) with UID="${NB_UID}" (`1000` by default) and in the 'users' group
# and make sure these dirs are writable by the `users` group.
RUN echo "auth requisite pam_deny.so" >> /etc/pam.d/su && \
    sed -i.bak -e 's/^%admin/#%admin/' /etc/sudoers && \
    sed -i.bak -e 's/^%sudo/#%sudo/' /etc/sudoers && \
    useradd --no-log-init --create-home --shell /bin/bash --uid "${NB_UID}" --no-user-group "${NB_USER}" && \
    mkdir -p "${PIP_VENV_DIR}" && \
    chown "${NB_USER}:${NB_GID}" "${PIP_VENV_DIR}" && \
    chmod g+w /etc/passwd && \
    fix-permissions "${PIP_VENV_DIR}" && \
    fix-permissions "/home/${NB_USER}"

# Create dirs for startup hooks
RUN mkdir /usr/local/bin/start-notebook.d && \
    mkdir /usr/local/bin/before-notebook.d

RUN echo "source ${PIP_VENV_DIR}/bin/activate" > /usr/local/bin/before-notebook.d/10activate_pip_env.sh
RUN chmod a+rx /usr/local/bin/before-notebook.d/10activate_pip_env.sh

USER ${NB_UID}

# taken from jupyter docker stacks foundation image, 2026/04
# Setup work directory for backward-compatibility
RUN mkdir -p "/home/${NB_USER}/work" && \
    fix-permissions "/home/${NB_USER}"

# Set up vim and venv for pip
COPY --chown=${NB_USER} vimrc /home/${NB_USER}/.vimrc
RUN python -m venv ${PIP_VENV_DIR}

# taken from jupyter docker stacks foundation image, 2026/04
# Copy local files as late as possible to avoid cache busting
COPY --chmod=a+rx run-hooks.sh start.sh /usr/local/bin/
# Configure container entrypoint
ENTRYPOINT ["tini", "-g", "--", "start.sh"]

WORKDIR /tmp

ARG HUB_VERSION
RUN source "${PIP_VENV_DIR}/bin/activate" && \
    pip install --upgrade pip && \
    pip install --no-cache-dir \
        # jupyter docker stacks base notebook, 2026/04 \
        'notebook>=7.2.2' jupyterlab 'jupyterhub=='"${HUB_VERSION}" \
        # basic packages to work in the engineering context \
        numpy scipy pandas matplotlib h5py \
        # pyvista for basic visualization of VTU files within Jupyter https://github.com/pyvista/pyvista/tree/main/docker \
        'pyvista[all]' 'ipywidgets<9.0.0' jupyter-server-proxy meshio trimesh 'trame>=2.5.2' 'trame-vtk>=2.5.8' 'trame-vuetify>=2.3.1' \
        # XFCE desktop environment in Jupyter https://github.com/jupyterhub/jupyter-remote-desktop-proxy \
        jupyter-remote-desktop-proxy \
        # C/C++ kernel: https://github.com/shiroinekotfs/jupyter-cpp-kernel/tree/master \
        jupyter-cpp-kernel \
        # Fortran: https://github.com/ZedThree/jupyter-fortran-kernel/tree/master \
        # TODO: Needs updating: check forks and inprovements form c-kernel; install like cpp-kernel (without explicit jupyter-kernelspec install)\
        jupyter-fortran-kernel \
        # s3 support via jupyter-fs \
        s3fs 'jupyter-fs[fsspec]' \
        jupyter-archive \
        pooch \
	    plot-serializer \
	    codemetapy && \
    jupyter server --generate-config && \
    jupyter lab clean && \
    fix-permissions "${PIP_VENV_DIR}" && \
    fix-permissions "/home/${NB_USER}"

# following five statements taken from docker stacks base notebook, 2026/04
ENV JUPYTER_PORT=8888
EXPOSE $JUPYTER_PORT
# Configure container startup
CMD ["start-notebook.py"]
# Copy local files as late as possible to avoid cache busting
COPY --chmod=a+rx start-singleuser.sh start-notebook.sh start-singleuser.py start-notebook.py /usr/local/bin/
COPY --chmod=a+rx docker_healthcheck.py /etc/jupyter/
COPY jupyter_server_config.py /etc/jupyter/

# Brand xfce desktop environment
COPY ./nfdi-branding/xfce/background_nfdi4ing_center.png /usr/share/backgrounds/xfce/
COPY ./nfdi-branding/xfce/xfce4-desktop.xml /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/
COPY ./nfdi-branding/jupyter_lab_config.py /etc/jupyter/
COPY ./nfdi-branding/overrides.json "${PIP_VENV_DIR}/share/jupyter/lab/settings/"

# configure jupyter-fs
RUN mkdir -p "/home/${NB_USER}/.config/fsspec"
# workaround for https://github.com/boto/boto3/issues/4435#issuecomment-2648819900 -> check for updates for clean solution
ENV AWS_REQUEST_CHECKSUM_CALCULATION=when_required \
    AWS_RESPONSE_CHECKSUM_VALIDATION=when_required

# following three statements taken from docker stacks base notebook, 2026/04
# Fix permissions on /etc/jupyter as root
USER root
RUN fix-permissions /etc/jupyter/
# Healthcheck
HEALTHCHECK --interval=3s --timeout=1s --start-period=3s --retries=3 \
    CMD /etc/jupyter/docker_healthcheck.py || exit 1

RUN --mount=type=bind,source=./nfdi-branding,target=/tmp/nfdi-branding \
    export PYTHON_VERSION=$(python --version | grep -Po '\d.[\d]+') && \
    mkdir ${PIP_VENV_DIR}/lib/python$PYTHON_VERSION/site-packages/jupyter_server/static/custom && \
    cp /tmp/nfdi-branding/css/custom.css ${PIP_VENV_DIR}/lib/python$PYTHON_VERSION/site-packages/jupyter_server/static/custom/

# Fortran kernel
RUN source "${PIP_VENV_DIR}/bin/activate" && git clone https://github.com/ZedThree/jupyter-fortran-kernel.git && \
    jupyter-kernelspec install jupyter-fortran-kernel/fortran_spec/ && rm -r jupyter-fortran-kernel && \
    fix-permissions "${PIP_VENV_DIR}" && fix-permissions "/home/${NB_USER}"

# RDM and Utility
RUN curl -fsSL https://deb.nodesource.com/setup_24.x | bash - && \
    apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    gitleaks unzip less nodejs black python3-pytest python3-pytest-pylint mypy && \
    apt-get clean -y && apt-get autoremove -y --purge && rm -rf /var/lib/apt/lists/*

RUN npm install -g --save-dev bash-language-server vscode-json-languageserver-bin yaml-language-server

USER ${NB_USER}
RUN source "${PIP_VENV_DIR}/bin/activate" && \
    pip install git+https://github.com/noamz1v/jupyterlab-snippets

RUN source "${PIP_VENV_DIR}/bin/activate" && \
    pip install 'python-lsp-server[all]' ruff jupyterlab-lsp
RUN ln -s / "${HOME}/.lsp_symlink"

COPY ./nfdi-branding/.snippets.json "/home/${NB_USER}/"

WORKDIR "${HOME}"
