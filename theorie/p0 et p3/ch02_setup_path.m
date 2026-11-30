function ch02_setup_path()
%CH02_SETUP_PATH  Initialise le chemin MATLAB pour le projet (fonctions communes et solveurs).

% 1. Ajouter le dossier courant du code au chemin MATLAB
here = fileparts(mfilename('fullpath'));
addpath(here);

% 2. Détecter et ajouter automatiquement YALMIP et SeDuMi s'ils ne sont pas encore chargés
if exist('sdpvar', 'file') ~= 2 || exist('sedumi', 'file') ~= 2
    candidate_dirs = {
        'D:\MATLAB_Toolboxes\YALMIP-develop'
        'D:\MATLAB_Toolboxes\sedumi-master'
        'C:\MATLAB_Toolboxes\YALMIP-develop'
        'C:\MATLAB_Toolboxes\sedumi-master'
        fullfile(here, '..', '..', 'YALMIP-develop')
        fullfile(here, '..', '..', 'sedumi-master')
    };
    for k = 1:numel(candidate_dirs)
        if exist(candidate_dirs{k}, 'dir')
            addpath(genpath(candidate_dirs{k}));
        end
    end
end

% 3. Afficher un avertissement si les solveurs restent introuvables
if exist('sdpvar', 'file') ~= 2 || exist('sedumi', 'file') ~= 2
    warning('YALMIP ou SeDuMi est introuvable. Veuillez ajouter ces deux boîtes à outils au chemin MATLAB.');
end
end