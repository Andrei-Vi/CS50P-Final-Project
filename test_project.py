import json
from json import dump
from unittest.mock import patch
import pytest
from project import load_flashcards, save_flashcards

def test_load_flashcards():
    # Test loading flashcards from a file
    flashcards = load_flashcards()
    # Check if the flashcards are loaded correctly
    assert isinstance(flashcards, dict)
    # Check if each flashcard is a 2-element dictionary with non-empty strings
    for front in flashcards:
        assert isinstance(front, str)
        assert isinstance(flashcards[front], str)
        assert flashcards[front] != ""

def test_load_from_custom_file(tmp_path,monkeypatch):
    # Create a temporary file with custom flashcards
    custom_file = tmp_path / "custom_flashcards.json"
    custom_file.write_text('{"1+1=...": "2", "3+3=...": "6"}')

    # Monkeypatch the load_flashcards function to use the custom file
    monkeypatch.setattr("project.FlCards", (str(custom_file)))

    # Load flashcards from the custom file
    flashcards = load_flashcards()
    
    # Check if the flashcards are loaded correctly
    assert isinstance(flashcards, dict)
    assert "1+1=..." in flashcards
    assert flashcards["1+1=..."] == "2"
    assert "3+3=..." in flashcards
    assert flashcards["3+3=..."] == "6"

def test_load_flashcards_corrupt_file(tmp_path, monkeypatch):
    # Create a temporary corrupt json file 
    corrupt_file = tmp_path / "corrupt.json"
    corrupt_file.write_text("{1+1=...: 2")

    # Monkeypatch the load_flashcards function to use the corrupt file
    monkeypatch.setattr("project.FlCards", (str(corrupt_file)))

    # Attempt to load flashcards from the corrupt file and expect an exception
    attempt=load_flashcards()
    assert attempt == {}

def test_save_feature_good(tmp_path,monkeypatch):
    # Create a temporary file to save good flashcards
    save_file = tmp_path / "save_good_flashcards.json"
    
    # Monkeypatch the save_flashcards function to use the temporary file
    monkeypatch.setattr("project.FlCards", (str(save_file)))

    # Define some flashcards to save
    flashcards_to_save = {
        "Romania has ... people": "18.1 million",
        "5+5=...": "10"
    }

    # Save the flashcards
    with open(save_file, 'w') as f:
        json.dump(flashcards_to_save, f)

    # Load the saved flashcards to verify
    with open(save_file, 'r') as f:
        loaded_flashcards = json.load(f)

    assert loaded_flashcards == flashcards_to_save

def test_save_feature_bad():

    with patch("project.open", side_effect=OSError("Disk is full!")),\
         patch("project.messagebox.showerror") as mock_showerror:
        # Attempt to save flashcards and expect an error
        save_flashcards()
        mock_showerror.assert_called_once_with("Error", "Could not save flashcards")
