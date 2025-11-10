# -*- coding: utf-8 -*-

import configparser
import os
import subprocess
import multiprocessing
from concurrent.futures import ThreadPoolExecutor

def generate_config_template(path='config.ini'):
    if not os.path.exists(path):
        config = configparser.ConfigParser()
        config['Settings'] = {
            'source_folder': 'C:/Path/To/Source',
            'target_folder': 'C:/Path/To/Target'
        }
        with open(path, 'w') as configfile:
            config.write(configfile)
        print(f'Config file template generated at {path}')
    else:
        print(f'Config file {path} already exists, not overwriting.')

def convert_mp3s(config_path='config.ini'):
    config = configparser.ConfigParser()
    config.read(config_path)
    source_folder = config['Settings']['source_folder']
    target_folder = config['Settings']['target_folder']

    if not os.path.isdir(source_folder):
        print(f'Source folder does not exist: {source_folder}')
        return
    if not os.path.isdir(target_folder):
        os.makedirs(target_folder)
        print(f'Target folder created: {target_folder}')

    cpu_count = multiprocessing.cpu_count()
    max_workers = max(1, int(cpu_count * 0.8))
    print(f'Using {max_workers} out of {cpu_count} CPUs')

    files = [f for f in os.listdir(source_folder) if f.lower().endswith('.mp3')]
    print(f'Found {len(files)} MP3 files to process.')

    def process_file(file):
        source_file = os.path.join(source_folder, file)
        target_file = os.path.join(target_folder, file)
        command = [
            'ffmpeg', '-y', '-i', source_file,
            '-codec:a', 'libmp3lame',
            '-qscale:a', '5',  # VBR ca. 96-128 kbps
            target_file
        ]
        result = subprocess.call(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f'Processed {file} with return code {result}')

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        executor.map(process_file, files)

if __name__ == '__main__':
    generate_config_template()
    convert_mp3s()
