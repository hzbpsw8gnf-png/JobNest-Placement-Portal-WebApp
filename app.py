from website import create_app

app = create_app()

# RunApp
if __name__ == '__main__':
    app.run(debug=True)