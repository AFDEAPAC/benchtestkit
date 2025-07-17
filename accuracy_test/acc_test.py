import hydra
import os
import re
import subprocess
from omegaconf import DictConfig, OmegaConf

def _set_envs(env_str):
    env_list = env_str.split()
    env = os.environ.copy()
    
    for item in env_list:
        key, value = item.split("=")
        env[key] = value

    return env

command_template = \
    "lm_eval --model (framework) --model_args pretrained=(model_name),add_bos_token=True,(model_settings) --tasks (task) (task_settings)"
def _set_command(framework, task, task_settings, model_name, model_settings):
    cmd = command_template
    cmd = cmd.replace("(framework)", framework)
    cmd = cmd.replace("(model_name)", model_name)
    cmd = cmd.replace("(model_settings)", model_settings)
    cmd = cmd.replace("(task)", task)
    cmd = cmd.replace("(task_settings)", task_settings)
    return cmd

def _compare_acc(cur, base, model_name):
    flexible, strict = cur
    flexible, strict = float(flexible), float(strict)
    base_flexible, base_strict = base[model_name]
    print(f"current: {flexible}/{strict}, base: {base_flexible}/{base_strict}")
    if base_flexible > flexible or base_strict > strict:
        print(f"\033[93m{model_name}: current acc is worse than base acc\033[0m")
    elif base_flexible == flexible and base_strict == strict:
        print(f"{model_name}: current acc is same as base acc")
    elif base_flexible <= flexible and base_strict <= strict:
        print(f"\033[92m{model_name}: current acc is better than base acc\033[0m")

    print("\n")


@hydra.main(version_base=None, config_path="", config_name="config")
def main(cfg : DictConfig) -> None:
    for task, task_settings in dict(cfg.tasks).items():
        for model_name, model_settings in dict(cfg.models).items():
            for env_str in cfg.env_set:
                env = _set_envs(env_str)
                cmd = _set_command(cfg.framework, task, task_settings, model_name, model_settings)
                print(f"Current model: {model_name}, env: {env_str}")
                result = subprocess.run(f"{cmd}".split(), capture_output=True, text=True, env=env)
                cur_acc = re.findall(r"exact_match\|.*?\|([0-9]+\.[0-9]+)", str(result.stdout))
                if not cur_acc:
                    print(result.stdout)
                    print(f"\033[93m{model_name}: cannot get current acc\033[0m")
                    print("\n")
                    continue

                _compare_acc(cur_acc, cfg.baseline, model_name.split("/")[-1])

if __name__ == "__main__":
    main()
